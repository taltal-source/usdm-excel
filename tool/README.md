# usdm-excel — ツール仕様

USDM (清水吉男方式) の Markdown ↔ Excel 双方向変換 CLI ツール。

## アーキテクチャ

| 層 | ファイル | 役割 |
|----|---------|------|
| データモデル | `src/usdm_excel/model.py` | IR (中間表現) データクラス |
| 入力 | `src/usdm_excel/md_parser.py` | Markdown → IR |
| 入力 | `src/usdm_excel/xlsx_reader.py` | Excel → IR |
| 出力 | `src/usdm_excel/md_writer.py` | IR → Markdown |
| 出力 | `src/usdm_excel/xlsx_writer.py` | IR → Excel |
| 検証 | `src/usdm_excel/validate.py` | IR → ValidationIssue リスト |
| CLI | `src/usdm_excel/cli.py` | `usdm` コマンド |

## Markdown フォーマット仕様

```markdown
# ドキュメントタイトル

> meta:
> - version: 0.1
> - updated: 2026-04-26

## REQ-001 要求テキスト

- **理由**: 要求の理由
- **説明**: 補足説明

### 仕様

- **SPEC-001-01** 仕様テキスト
  - 確認方法: E2Eテスト
- **SPEC-001-02** 別の仕様テキスト
```

**パース規則**:
- `## REQ-xxx` で要求ブロック開始 (`REQ-` で始まる任意の英数記号)
- `### 仕様` 以降の `- **SPEC-xxx-yyy**` が仕様行
- 要求直下の `- **理由**:` / `- **説明**:` が要求属性
- `> meta:` ブロックはドキュメントメタデータ

## Excel フォーマット仕様

シート名: ドキュメントタイトルの先頭31文字

| 行 | 内容 |
|----|------|
| 1 | タイトル行 (`タイトル: <title>`) — 全列マージ |
| 2〜 | メタデータ行 (`meta: key: value`) — あれば |
| 次 | ヘッダ行 (要求ID / 要求 / 理由 / 説明 / 仕様ID / 仕様 / 確認方法) |
| 以降 | 要求行・仕様行の繰り返し |

- **要求行**: 要求ID が入っている行 (薄青塗りつぶし)
- **仕様行**: 仕様ID が入っている行 (要求ID は空)

## CLI サブコマンド

```bash
# 雛形生成
uv run usdm init [output.md] [-t タイトル] [--force]

# Markdown → Excel
uv run usdm md2xlsx <input.md> [-o output.xlsx] [--check]

# Excel → Markdown
uv run usdm xlsx2md <input.xlsx> [-o output.md] [--check]

# 検証 (ID重複・形式・仕様なし要求)
uv run usdm validate <file.md|xlsx>
```

`--check`: 変換後に往復検証。差分があれば警告を出して exit code 1。

## テスト

```bash
cd /workspaces/usdm-excel
uv run pytest -v
```

## 開発ドキュメント (アーカイブ)

- `docs/spec.md` — ツールが生まれた背景・目的
- `docs/plans/phase1-mvp.md` — Phase 1 の設計決定
- `docs/handoff.md` — ツール開発の引き継ぎメモ
