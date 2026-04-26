# Claude Code 向けガイド

このファイルはコンテナ内で Claude Code を起動したときに自動で読まれます。

## セッション開始時に必ず読むファイル

1. `spec.md` — プロジェクト背景・目的・進め方
2. `docs/plans/phase1-mvp.md` — 現フェーズの実装計画(設計決定・ファイル構成)
3. `docs/handoff.md` — 前セッションの引き継ぎ事項(現状・次のタスク・注意点)

## セッション終了前に必ず行うこと

`docs/handoff.md` を更新して、次セッションが続きから作業できる状態にする。

## アーキテクチャ概要

| 層 | ファイル | 役割 |
|----|---------|------|
| データモデル | `src/usdm_excel/model.py` | IR (中間表現) データクラス |
| 入力 | `src/usdm_excel/md_parser.py` | Markdown → IR |
| 入力 | `src/usdm_excel/xlsx_reader.py` | Excel → IR |
| 出力 | `src/usdm_excel/md_writer.py` | IR → Markdown |
| 出力 | `src/usdm_excel/xlsx_writer.py` | IR → Excel |
| CLI | `src/usdm_excel/cli.py` | `usdm md2xlsx` / `usdm xlsx2md` |

## コマンド

```bash
uv run usdm md2xlsx <input.md> -o <output.xlsx>
uv run usdm xlsx2md <input.xlsx> -o <output.md>
uv run pytest
```

## 注意事項

- このプロジェクトは Devcontainer 内で完結して開発する
- Claude との会話履歴はマウントしていないため毎セッション新規になる
- `docs/handoff.md` を橋渡しとして使う  
