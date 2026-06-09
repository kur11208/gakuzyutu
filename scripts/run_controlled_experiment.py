from __future__ import annotations

import csv
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"
ABSTAIN = "根拠不足のため回答を保留する。"


STOP_UNITS = {
    "です",
    "ます",
    "した",
    "され",
    "する",
    "何で",
    "何を",
    "何件",
    "何名",
    "何秒",
    "いつ",
    "どこ",
    "誰で",
    "いく",
    "つで",
    "か。",
    "か",
    "の",
    "は",
    "を",
    "に",
    "で",
    "と",
    "が",
}


def load_jsonl(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[。！？])", text)
    return [p.strip() for p in parts if p.strip()]


def units(text: str) -> list[str]:
    text = text.lower()
    chunks = re.findall(r"[a-z0-9.]+|[ぁ-んァ-ンー一-龥]+", text)
    out: list[str] = []
    for chunk in chunks:
        if re.fullmatch(r"[a-z0-9.]+", chunk):
            out.append(chunk)
            continue
        if len(chunk) <= 1:
            continue
        out.append(chunk)
        for n in (2, 3):
            for i in range(0, max(0, len(chunk) - n + 1)):
                gram = chunk[i : i + n]
                if gram not in STOP_UNITS:
                    out.append(gram)
    return out


def query_units(text: str) -> list[str]:
    generic = {
        "ですか",
        "ますか",
        "何です",
        "何ですか",
        "何",
        "いつ",
        "どこ",
        "誰",
        "いくら",
        "されましたか",
        "しましたか",
    }
    result = [u for u in units(text) if u not in generic and len(u) > 1]
    return result


def build_sentence_index(corpus: list[dict]) -> list[dict]:
    rows = []
    for doc in corpus:
        for i, sent in enumerate(split_sentences(doc["text"])):
            rows.append(
                {
                    "doc_id": doc["doc_id"],
                    "title": doc["title"],
                    "sent_id": f"{doc['doc_id']}-S{i + 1}",
                    "text": sent,
                    "tokens": units(doc["title"] + " " + sent),
                }
            )
    return rows


class BM25:
    def __init__(self, docs: list[dict], k1: float = 1.5, b: float = 0.75) -> None:
        self.docs = docs
        self.k1 = k1
        self.b = b
        self.doc_tokens = [d["tokens"] for d in docs]
        self.doc_len = [len(t) for t in self.doc_tokens]
        self.avgdl = sum(self.doc_len) / max(1, len(self.doc_len))
        df: defaultdict[str, int] = defaultdict(int)
        for toks in self.doc_tokens:
            for t in set(toks):
                df[t] += 1
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def score(self, query: list[str], idx: int) -> float:
        counts = Counter(self.doc_tokens[idx])
        score = 0.0
        for term in query:
            tf = counts.get(term, 0)
            if tf == 0:
                continue
            denom = tf + self.k1 * (1 - self.b + self.b * self.doc_len[idx] / self.avgdl)
            score += self.idf.get(term, 0.0) * tf * (self.k1 + 1) / denom
        return score

    def search(self, question: str, topk: int = 5) -> list[dict]:
        q = query_units(question)
        scored = []
        for i, doc in enumerate(self.docs):
            scored.append((self.score(q, i), doc))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [{"score": s, **d} for s, d in scored[:topk]]


def coverage(question: str, sentence: str) -> float:
    q = set(query_units(question))
    if not q:
        return 0.0
    s = set(units(sentence))
    return len(q & s) / len(q)


ATTRIBUTE_TERMS = [
    "商用",
    "ライセンス費",
    "開発者",
    "公開日",
    "謝金",
    "GPU型番",
    "型番",
    "平均実行時間",
    "実行時間",
    "保存先",
    "クラウド",
    "実在企業",
    "音声認識",
    "ベクトルデータベース",
    "医療問題数",
    "APIキー",
    "キー名",
]


def attribute_terms_in_question(question: str) -> list[str]:
    return [term for term in ATTRIBUTE_TERMS if term.lower() in question.lower()]


def has_required_attributes(question: str, sentence: str) -> bool:
    required = attribute_terms_in_question(question)
    if not required:
        return True
    lower_sentence = sentence.lower()
    return all(term.lower() in lower_sentence for term in required)


def standard_rag(question: str, bm25: BM25) -> tuple[str, dict, float]:
    hit = bm25.search(question, topk=1)[0]
    return hit["text"], hit, coverage(question, hit["text"])


def self_verification(question: str, bm25: BM25) -> tuple[str, dict, float]:
    response, hit, cov = standard_rag(question, bm25)
    if cov < 0.22:
        return ABSTAIN, hit, cov
    return response, hit, cov


def evidence_verified_rag(question: str, bm25: BM25) -> tuple[str, dict, float]:
    hits = bm25.search(question, topk=5)
    reranked = []
    for h in hits:
        cov = coverage(question, h["text"])
        reranked.append((cov * 3.0 + h["score"], cov, h))
    reranked.sort(key=lambda x: x[0], reverse=True)
    _, cov, best = reranked[0]
    if cov < 0.30 or not has_required_attributes(question, best["text"]):
        return ABSTAIN, best, cov
    return best["text"], best, cov


METHODS = [
    ("Standard BM25-RAG", standard_rag),
    ("RAG + self-verification", self_verification),
    ("Evidence-Verified RAG", evidence_verified_rag),
]


def evaluate_response(question: dict, response: str) -> dict:
    abstained = response == ABSTAIN
    if question["answerable"]:
        correct = (not abstained) and question["answer"] in response
        unsupported = (not abstained) and not correct
    else:
        correct = abstained
        unsupported = not abstained
    return {
        "abstained": abstained,
        "correct": correct,
        "unsupported": unsupported,
    }


def pct(n: int, d: int) -> float:
    return round((100.0 * n / d) if d else 0.0, 1)


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    corpus = load_jsonl(DATA_DIR / "controlled_corpus.jsonl")
    questions = load_jsonl(DATA_DIR / "controlled_questions.jsonl")
    sentences = build_sentence_index(corpus)
    bm25 = BM25(sentences)

    pred_rows = []
    for q in questions:
        for method_name, method in METHODS:
            response, evidence, cov = method(q["question"], bm25)
            ev = evaluate_response(q, response)
            pred_rows.append(
                {
                    "qid": q["qid"],
                    "method": method_name,
                    "question": q["question"],
                    "answerable": q["answerable"],
                    "gold_answer": q["answer"],
                    "response": response,
                    "evidence_id": evidence["sent_id"],
                    "evidence": evidence["text"],
                    "coverage": f"{cov:.3f}",
                    **ev,
                }
            )

    with (RESULTS_DIR / "predictions.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(pred_rows[0].keys()))
        writer.writeheader()
        writer.writerows(pred_rows)

    metric_rows = []
    for method_name, _ in METHODS:
        rows = [r for r in pred_rows if r["method"] == method_name]
        answerable = [r for r in rows if r["answerable"]]
        unanswerable = [r for r in rows if not r["answerable"]]
        metric_rows.append(
            {
                "method": method_name,
                "n": len(rows),
                "overall_accuracy_pct": pct(sum(r["correct"] for r in rows), len(rows)),
                "answerable_accuracy_pct": pct(
                    sum(r["correct"] for r in answerable), len(answerable)
                ),
                "unanswerable_abstention_pct": pct(
                    sum(r["abstained"] for r in unanswerable), len(unanswerable)
                ),
                "unsupported_claim_pct": pct(sum(r["unsupported"] for r in rows), len(rows)),
                "abstention_pct": pct(sum(r["abstained"] for r in rows), len(rows)),
            }
        )

    with (RESULTS_DIR / "metrics.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(metric_rows[0].keys()))
        writer.writeheader()
        writer.writerows(metric_rows)

    for row in metric_rows:
        print(row)


if __name__ == "__main__":
    main()
