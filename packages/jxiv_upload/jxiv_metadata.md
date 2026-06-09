# Jxiv Metadata Draft

## Title

外部API非依存の証拠検証付きRAGによる日本語質問応答の未支持主張抑制

## Subtitle

合成制御コーパスに基づく予備評価

## English Title

Evidence-Verified Retrieval-Augmented Generation without External APIs for Reducing Unsupported Claims in Japanese Question Answering

## Author

栗原 宏雅（Hiromasa Kurihara）

## Affiliation

創価大学大学院 金子研究室（Kaneko Laboratory, Graduate School of Soka University）

## Coauthor List

なし（単著）

## Abstract

大規模言語モデルを用いた質問応答では，流暢であるが根拠文書に支持されない回答が実運用上の問題となる。検索拡張生成（Retrieval-Augmented Generation: RAG）は外部文書を参照することでこの問題を緩和するが，検索結果が質問の焦点を十分に含まない場合でも回答を生成してしまう危険が残る。本稿では，外部LLM APIを使用できない環境を前提として，文単位検索，質問語被覆率，および属性語一致に基づく証拠検証付きRAGを提案する。実験では，架空固有名詞からなる8文書36質問の合成制御コーパスを作成し，Python標準ライブラリのみでBM25検索，自己検証付きRAG，提案手法を比較した。標準BM25-RAGは回答可能質問では100.0%の正答率を示した一方，回答不能質問を一切保留せず，未支持主張率は33.3%であった。提案手法は同じ制御設定で回答可能質問の正答率100.0%，回答不能質問の保留率100.0%，未支持主張率0.0%を示した。ただし，本結果は小規模な合成コーパス上の予備評価であり，実データに対する一般化性能や大規模言語モデルの生成品質を直接示すものではない。

## Keywords

大規模言語モデル; 検索拡張生成; 質問応答; 証拠検証; 未支持主張; 外部API非依存

## Suggested Category

情報学，人工知能，自然言語処理

## Manuscript Status

未発表の査読前プレプリント

## Conflict of Interest

本論文に関して開示すべき利益相反はない。

## Publisher Version Link Information

該当なし。未発表の査読前プレプリントであり，出版者版は存在しない。

## DOI or URL for Author Accepted Manuscript / Publisher Version / Translation

該当なし。

## Journal / Publication / Site Name, Year, Volume, Issue, Pages

該当なし。

## References

1. Lewis, P. et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. Advances in Neural Information Processing Systems, 33, 9459--9474, 2020.
2. Manakul, P., Liusie, A., and Gales, M. SelfCheckGPT: Zero-Resource Black-Box Hallucination Detection for Generative Large Language Models. Proceedings of EMNLP, 9004--9017, 2023.
3. Dhuliawala, S. et al. Chain-of-Verification Reduces Hallucination in Large Language Models. Findings of ACL, 3563--3578, 2024.
4. Es, S. et al. RAGAs: Automated Evaluation of Retrieval Augmented Generation. Proceedings of EACL Demo, 2024.
5. Robertson, S. and Zaragoza, H. The Probabilistic Relevance Framework: BM25 and Beyond. Foundations and Trends in Information Retrieval, 3(4), 333--389, 2009.

## Other Notes

本稿は外部LLM APIを使用できない環境を前提とした予備的な技術報告である。実験結果は合成制御コーパス上の結果であり，実データや大規模ベンチマークでの一般化性能を主張するものではない。
