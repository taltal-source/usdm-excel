# Claude Code 向けガイド

このリポジトリは **USDM 要件定義の作業場** です。
変換ツール (`tool/`) の開発はフリーズ済みです。

## セッション開始時に読むファイル

1. `README.md` — 運用フローとコマンド早見表
2. `requirements.md` — 要件定義の現状

## 作業の進め方

`requirements.md` を中心に、ユーザと対話しながら要求・仕様を整理します。
運用フローは `README.md` を参照してください。

## コマンド

```bash
uv run usdm md2xlsx requirements.md
uv run usdm xlsx2md requirements.xlsx -o requirements.md
uv run usdm validate requirements.md
uv run pytest
```

## ツール改修が必要な場合

`tool/docs/` にアーカイブがあります。`tool/src/usdm_excel/` を編集し `uv run pytest` で確認してください。
