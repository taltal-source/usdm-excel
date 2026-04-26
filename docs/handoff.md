# 引き継ぎノート

## 現在の状態

Phase 1 MVP 完了。全17テストグリーン、手動検証も通過済み。

## 完了済み

- [x] Devcontainer 設定 (`.devcontainer/`)
- [x] CLAUDE.md (コンテナ内 Claude 向けガイド)
- [x] プロジェクト構成 (`pyproject.toml`, `src/`, `tests/`)
- [x] IR データモデル (`model.py`)
- [x] MD パーサ + ライタ (`md_parser.py`, `md_writer.py`)
- [x] XLSX リーダ + ライタ (`xlsx_reader.py`, `xlsx_writer.py`)
  - メタデータ (`version`, `updated` 等) を `meta: key: value` 形式でタイトル行とヘッダ行の間に格納
  - Excel → MD 往復でメタデータが完全にロスレスで往復できることを確認済み
- [x] CLI (`cli.py`)
- [x] テスト (`tests/`) — 17テスト、round-trip 含む
- [x] Phase 1 検証手順 (phase1-mvp.md 手順1-5) 全通過

## 次にやること (Phase 2 候補)

- [ ] README.md の作成 (インストール・CLI使用例・MD/Excel仕様・運用ワークフロー)
- [ ] `usdm init` コマンド: USDM 空雛形 MD を生成
- [ ] `usdm validate` コマンド: ID 重複・仕様のない要求などのチェック

## 注意事項

- 社内プロキシがある場合は `.devcontainer/Dockerfile` の proxy 行を有効化する
- Excel のメタデータは `meta: key: value` 形式でタイトル行直後に格納。灰色斜体で表示
- Excel のタイトルは 1 行目 A1 セルに「タイトル: <title>」で格納
- MD パーサは `re` モジュールのみ使用 (外部ライブラリなし)
