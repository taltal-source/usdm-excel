# 引き継ぎノート

## 現在の状態

Phase 1 + Phase 2 コマンド追加 完了。全24テストグリーン。

## 完了済み

- [x] Devcontainer 設定 (`.devcontainer/`)
- [x] CLAUDE.md (コンテナ内 Claude 向けガイド)
- [x] プロジェクト構成 (`pyproject.toml`, `src/`, `tests/`)
- [x] IR データモデル (`model.py`)
- [x] MD パーサ + ライタ (`md_parser.py`, `md_writer.py`)
- [x] XLSX リーダ + ライタ (`xlsx_reader.py`, `xlsx_writer.py`)
  - メタデータ (`version`, `updated` 等) を `meta: key: value` 形式でタイトル行とヘッダ行の間に格納
- [x] CLI (`cli.py`) — `md2xlsx` / `xlsx2md` / `init` / `validate`
  - `usdm init`: USDM 雛形 MD を生成 (`-t` でタイトル指定、`--force` で上書き)
  - `usdm validate`: ID 重複・形式不正・仕様なし要求を検証 (.md / .xlsx 両対応)
- [x] バリデーションモジュール (`validate.py`)
- [x] テスト (`tests/`) — 24テスト、round-trip + validate 含む
- [x] README.md

## 次にやること

現在の機能は実用可能な状態。次の候補:

- [ ] Phase 3: AI 支援コマンド (対話ログや既存メモから USDM たたきを生成)
- [ ] Phase 4: 複数シート/グループ対応
- [ ] `usdm validate --strict` モード (警告もエラー扱い)
- [ ] 実際に要件定義作業で使ってみてフィードバックを拾う

## 注意事項

- 社内プロキシがある場合は `.devcontainer/Dockerfile` の proxy 行を有効化する
- Excel のメタデータは `meta: key: value` 形式でタイトル行直後に格納。灰色斜体で表示
- Excel のタイトルは 1 行目 A1 セルに「タイトル: <title>」で格納
- MD パーサは `re` モジュールのみ使用 (外部ライブラリなし)
- 要求IDの形式: `REQ-\d+`、仕様IDの形式: `SPEC-\d+-\d+`
