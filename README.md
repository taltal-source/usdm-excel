# USDM 要件定義ワークスペース

このリポジトリは USDM (清水吉男方式) を使った要件定義の作業場です。
Markdown で要件を管理し、打ち合わせ時は Excel に変換して使います。

## セットアップ

1. VS Code で「Reopen in Container」を実行
2. コンテナ内ターミナルで依存を解決

```bash
uv sync
```

これだけで `uv run usdm ...` がルートから動きます。

## 日常の運用フロー

| ステップ | 操作 |
|----------|------|
| 1. たたき作成 | Claude と対話しながら `requirements.md` を編集 |
| 2. 自分で修正 | エディタで `requirements.md` を直接編集 |
| 3. Excel 化 | `uv run usdm md2xlsx requirements.md` |
| 4. Aさんと精緻化 | `requirements.xlsx` を渡してレビュー・修正 |
| 5. Excel の修正を反映 | `uv run usdm xlsx2md requirements.xlsx -o requirements.md` |
| 6. 3〜5 を繰り返す | — |

## コマンド早見表

```bash
# Markdown → Excel
uv run usdm md2xlsx requirements.md

# Excel → Markdown
uv run usdm xlsx2md requirements.xlsx -o requirements.md

# ID重複・形式チェック
uv run usdm validate requirements.md

# 往復変換で差分がないか確認
uv run usdm md2xlsx requirements.md --check
```

## ファイル構成

```
./
├── requirements.md    ← 要件定義本体 (ここを編集する)
├── requirements.xlsx  ← Aさんとのやり取り用 (gitignore 済み)
└── tool/              ← 変換ツール一式 (普段は触らない)
    └── README.md      ← ツール仕様・フォーマット詳細
```

ツールの詳細仕様 (MD/Excel フォーマット、テスト、開発手順) は [`tool/README.md`](tool/README.md) を参照してください。
