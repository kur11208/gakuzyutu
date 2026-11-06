# Jxiv投稿用パッケージ

## ソースコードの制作方法（生成AI利用の明示）

**このリポジトリで公開しているソースコードの記述・修正（コーディング）は、すべて生成AIが担当しました。本人が手書きで実装したコードとして提示するものではありません。**

本人はテーマの選定、目的・要件の整理、AIへの指示、動作確認、結果の読み取り、改善方針の判断などに関わっています。ただし、担当した内容・検証済みの範囲はプロジェクトごとに異なります。学習時に取り組んだ演習と、GitHubで公開しているコードの制作方法は分けて説明します。

このリポジトリは、手書きのコーディング能力の証明ではなく、**生成AIを活用した開発、要件整理、検証・評価、改善の取り組み**を示す成果物です。


このフォルダは，外部LLM APIを使用しない言語モデル関連の査読前プレプリントを作成するための作業一式である。

## 主要ファイル

- `packages/jxiv_upload/jxiv_noapi_lm_preprint.pdf`: JxivにアップロードするPDF
- `packages/jxiv_upload/jxiv_metadata.md`: 投稿フォームに貼る書誌情報
- `packages/jxiv_submission_package.zip`: PDF，メタデータ，データ，コード，結果をまとめたZIP
- `paper/jxiv_noapi_lm_preprint.md`: 論文本体の原稿
- `scripts/run_controlled_experiment.py`: 外部APIを使わない実験スクリプト
- `results/metrics.csv`: 実験結果

## 再実行

```powershell
python .\scripts\run_controlled_experiment.py
python .\scripts\build_jxiv_pdf.py
```

実験はPython標準ライブラリのみで再実行できる。PDF生成にはReportLabを使用する。
