# usdm-excel

USDM (Universal Specification Description Manner) の Markdown ↔ Excel 双方向変換 CLI ツール。

## セットアップ

Devcontainer 内で作業することを前提とします。

1. VS Code で「Reopen in Container」を実行
2. コンテナ内ターミナルで依存をインストール

```bash
uv sync
```

## 使い方

```bash
# Markdown → Excel
uv run usdm md2xlsx requirements.md -o requirements.xlsx

# Excel → Markdown
uv run usdm xlsx2md requirements.xlsx -o requirements.md

# 変換後に往復確認 (差分があれば警告)
uv run usdm md2xlsx requirements.md --check
```

## Markdown 形式

```markdown
# ドキュメントタイトル

> meta:
> - version: 0.1
> - updated: 2026-04-26

## REQ-001 要求テキスト

- **理由**: 要求の理由
- **説明**: 要求の補足説明

### 仕様

- **SPEC-001-01** 仕様テキスト
  - 確認方法: E2Eテスト
- **SPEC-001-02** 別の仕様テキスト
```

**パース規則**:
- `## REQ-xxx` で要求ブロック開始
- `### 仕様` 以降が仕様リスト
- 要求直下の `- **理由**:` / `- **説明**:` が要求属性

## Excel 形式

シート名: ドキュメントタイトルの先頭31文字 (先頭行はタイトル、メタデータ行、ヘッダの順)

| 要求ID | 要求 | 理由 | 説明 | 仕様ID | 仕様 | 確認方法 |
|--------|------|------|------|--------|------|----------|
| REQ-001 | ユーザが認証できること | … | … | | | |
| | | | | SPEC-001-01 | ID/PWでログイン | E2Eテスト |

- **要求行**: 要求ID が入っている行
- **仕様行**: 仕様ID が入っている行 (要求ID は空)

## 要件定義の進め方 (spec.md との対応)

| ステップ | 操作 |
|----------|------|
| 1. たたき作成 | Claude と対話 → `.md` 生成 |
| 2. 自分で修正 | エディタで `.md` 編集 |
| 3. Excel 化 | `usdm md2xlsx` |
| 4. Aさんと精緻化 | Excel を渡す、紙でレビュー |
| 5. Excel 修正 | Excel を更新 |
| 6. MD に戻す | `usdm xlsx2md` |
| 7. 3〜6 を繰り返す | — |

## テスト

```bash
uv run pytest
```

## Claude Code セッション継続

このプロジェクトでは `~/.claude` のマウントはしません。
コンテナ内で Claude を起動したら次のファイルを最初に読ませてください。

1. `spec.md`
2. `docs/plans/phase1-mvp.md`
3. `docs/handoff.md`

セッション終了前に `docs/handoff.md` を更新してください。
