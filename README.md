# Jxiv投稿用パッケージ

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
