# アップロード用ファイル

Jxivの本文PDF欄には `jxiv_noapi_lm_preprint.pdf` をアップロードする。

投稿フォームに入力する内容は `FORM_INPUTS.md` または `jxiv_metadata.md` を参照する。

補足資料を添付できる場合は，作業フォルダ直下の `packages/jxiv_submission_package.zip` を添付する。ZIPには次のファイルが含まれる。

- 論文PDF
- 投稿フォーム用メタデータ
- Markdown原稿
- 合成制御コーパス
- 質問データ
- 予測結果
- 集計結果
- 実験再実行スクリプト

外部LLM APIは使用していない。実験結果は `python run_controlled_experiment.py` で再計算できる。
