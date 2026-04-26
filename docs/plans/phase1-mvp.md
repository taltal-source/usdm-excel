# USDM Markdown ↔ Excel 変換ツール 実装計画

## Context

JTC社内でClaude Codeを用いた高速開発の先行事例を作るため、業務担当(Aさん)と開発担当(本人)の2人で要件定義を高速に回したい。Aさんは Markdown を扱えないため Excel ベースで合意形成、本人とAIは Markdown ベースで作業する。両者を**ロスレス・往復可能**に変換するCLIツールを作る。形式は USDM(清水吉男方式)。

社内ルール上、開発は Devcontainer 内で完結させる。Claude Code もコンテナ内で動かす。コンテナ境界をまたぐと会話履歴は途切れるので、**履歴永続化(マウント)はしない**。代わりに**プラン・引き継ぎ事項を MD でリポジトリに書き残す**ことで、新しい Claude セッションでもファイルを読めば続きから作業できる状態を保つ。これは社内展開時にも履歴データではなくドキュメントが残る形になり、ナレッジ化と整合する。

ツールが安定したら社内ナレッジとして他PJへ展開できるよう、列定義・USDM のスキーマは外部設定で差し替えられる構造を意識する(MVP では固定で出して後で抽象化)。

## 決定事項(Phase 1での確認結果)

| 項目 | 決定 |
|------|------|
| USDM 表形式 | 標準的なUSDM(要求ID/要求/理由/説明/仕様ID/仕様)で開始 |
| 実装言語 | Python 3.12 + openpyxl |
| 開発環境 | Devcontainer 内に Claude Code 同梱。履歴マウントはせず、引き継ぎは `docs/handoff.md` 等 MD ファイルで行う |
| MVPスコープ | Markdown ↔ Excel 双方向変換 のみ |
| MD表現 | 階層見出し + 箇条書き(MDは本人が編集する想定なので往復確実性を優先) |

## ファイル/データ仕様

### Markdown 形式 (人が読みやすく、AIが書きやすく、機械的に往復可能)

```markdown
# <ドキュメントタイトル>

> meta:
> - version: 0.1
> - updated: 2026-04-26

## REQ-001 ユーザがログインできること

- **理由**: 社内システムと連携したい
- **説明**: ID/PW 認証を提供する

### 仕様

- **SPEC-001-01** ID と PW でログインできる
  - 確認方法: E2Eテスト
- **SPEC-001-02** 5回失敗でロックアウトされる
  - 確認方法: 手動
```

**パース規則**:
- `# <title>` ドキュメントタイトル(1回のみ)
- `## <ID> <要求テキスト>` 要求(`<ID>` は `REQ-` で始まる連続英数記号)
- 要求直下の `- **理由**:` `- **説明**:` は属性として吸い上げる
- `### 仕様` セクション配下の `- **<ID>** <仕様テキスト>` を仕様行
- 仕様直下のサブ箇条 `- 確認方法: ...` をオプション属性

属性キーは設定でホワイトリスト化(`reason`/`description`/`confirm`)。未知の属性は警告して保持(round-trip ロスレスのため)。

### Excel 形式 (Aさんが見るマスター表現)

シート名: `USDM` (将来は複数シート対応)

| 列 | キー | 説明 |
|----|------|------|
| A | 要求ID | REQ-xxx (要求行のみ) |
| B | 要求 | 要求テキスト (要求行のみ) |
| C | 理由 | (要求行のみ) |
| D | 説明 | (要求行のみ) |
| E | 仕様ID | SPEC-xxx (仕様行のみ) |
| F | 仕様 | 仕様テキスト (仕様行のみ) |
| G | 確認方法 | (仕様行のみ、任意) |

行構成: `要求行` → `仕様行*` → `要求行` → ... の繰り返し。1行目はヘッダ。
書式は openpyxl で軽くスタイリング(ヘッダ太字・列幅・折返し・要求行の薄色塗りつぶし)。

### 中間表現 (IR)

両フォーマットが共有する Python データクラス。`src/usdm_excel/model.py`。

```python
@dataclass
class Spec:
    id: str
    text: str
    confirm: str | None = None
    extras: dict[str, str] = field(default_factory=dict)  # round-trip保持

@dataclass
class Requirement:
    id: str
    text: str
    reason: str | None = None
    description: str | None = None
    specs: list[Spec] = field(default_factory=list)
    extras: dict[str, str] = field(default_factory=dict)

@dataclass
class Document:
    title: str
    meta: dict[str, str]
    requirements: list[Requirement]
```

## リポジトリ構成 (Phase 1 完了時)

```
usdm-excel/
├── .devcontainer/
│   ├── devcontainer.json      # VS Code Dev Containers 設定
│   └── Dockerfile             # python:3.12 + Node + Claude Code
├── .claude/
│   └── settings.json          # 既存
├── docs/
│   ├── plans/                 # 各フェーズのプラン(本ファイルもここへコピーして版管理)
│   │   └── phase1-mvp.md
│   └── handoff.md             # 直近のセッション末尾に更新する引き継ぎノート
├── src/usdm_excel/
│   ├── __init__.py
│   ├── model.py               # IR (上記データクラス)
│   ├── md_parser.py           # MD → IR
│   ├── md_writer.py           # IR → MD
│   ├── xlsx_reader.py         # XLSX → IR
│   ├── xlsx_writer.py         # IR → XLSX
│   └── cli.py                 # `usdm md2xlsx` / `usdm xlsx2md`
├── tests/
│   ├── fixtures/
│   │   ├── sample.md
│   │   └── sample.xlsx
│   ├── test_roundtrip.py      # MD→XLSX→MD と XLSX→MD→XLSX が等価
│   ├── test_md_parser.py
│   └── test_xlsx_reader.py
├── pyproject.toml             # uv / hatch ベースで CLI エントリ登録
├── README.md                  # 使い方・MD仕様・Excel仕様
└── spec.md                    # 既存(背景ドキュメント、後で整理)
```

## Phase 0: Devcontainer 整備 (最初にやる作業)

ホスト側で行う(Claude Code はコンテナ外でこの計画を実行する人=本人 or ホスト Claude)。

1. `.devcontainer/Dockerfile` を作成
   - ベース: `mcr.microsoft.com/devcontainers/python:3.12`
   - Node.js LTS を `features` で追加(Claude Code 用)
   - `npm i -g @anthropic-ai/claude-code` を Dockerfile で実行
   - `uv` をインストール(Python依存管理)
2. `.devcontainer/devcontainer.json` を作成
   - **`~/.claude` のマウントはしない**(本計画の方針)
   - `mounts`: ホストの `~/.gitconfig` を read-only でバインド(コミット時の identity 用、必要に応じて)
   - `postCreateCommand`: `uv sync`
   - `customizations.vscode.extensions`: Python, Markdown All in One
3. 引き継ぎドキュメントを用意
   - `docs/plans/phase1-mvp.md` … 本プランのコピー(コンテナ内 Claude が最初に読む)
   - `docs/handoff.md` … 「現在の状態」「次にやること」「注意点」を書く運用ノート。雛形を Phase 0 で作成
4. 動作確認手順
   - VS Code で「Reopen in Container」
   - コンテナ内ターミナルで `claude` を起動 → 新規セッションになるので、最初に `spec.md` と `docs/plans/phase1-mvp.md` と `docs/handoff.md` を読ませる
   - 以降のコーディング作業はコンテナ内 Claude Code で行う。セッション終了前に `docs/handoff.md` を更新して次セッションに渡す

> **Phase 0 重要点**: 社内プロキシがある場合は Dockerfile で `ENV HTTP_PROXY/HTTPS_PROXY` を設定する必要あり。承認のあるレジストリ(npm/pip)も同様。本人の社内ネットワーク状況に合わせて要調整(計画段階では一般的な構成で書く)。

> **会話継続の運用**: コンテナ内 Claude は毎セッション新規。必ず `spec.md` → `docs/plans/<現フェーズ>.md` → `docs/handoff.md` の順で読ませる運用を README に明記する。長期的には `CLAUDE.md` にこの読み込み順を書いておけばコンテナ内 Claude が自動で参照する。

## Phase 1: MVP 実装 (コンテナ内で実施)

実装順:

1. **プロジェクト雛形** (`pyproject.toml`, `uv` で `openpyxl`, `pytest`, `mistune` or `markdown-it-py` を依存追加)。CLI エントリは `usdm = "usdm_excel.cli:main"`。
2. **IR データモデル** (`src/usdm_excel/model.py`) — 上記データクラスを定義。
3. **MD パーサ** (`src/usdm_excel/md_parser.py`)
   - `markdown-it-py` でトークン化 → IR 構築
   - 要求/仕様の見出しレベル・属性キーは定数で定義
   - 未知属性は `extras` に保持
4. **MD ライタ** (`src/usdm_excel/md_writer.py`) — IR から Markdown を文字列生成
5. **XLSX リーダ** (`src/usdm_excel/xlsx_reader.py`)
   - openpyxl でシート読込
   - ヘッダ行で列マッピングを動的解決(ハードコード列番号にしない)
   - 要求行/仕様行の判別: 要求IDが入っていれば要求行、空で仕様IDがあれば仕様行
6. **XLSX ライタ** (`src/usdm_excel/xlsx_writer.py`)
   - openpyxl でシート生成、ヘッダ・列幅・折返し・要求行塗りつぶしを設定
7. **CLI** (`src/usdm_excel/cli.py`)
   - `usdm md2xlsx <input.md> -o <output.xlsx>`
   - `usdm xlsx2md <input.xlsx> -o <output.md>`
   - `--check` で round-trip 検証(変換後再変換して diff)
8. **テスト** (`tests/`)
   - 単体: MD→IR / IR→MD / XLSX→IR / IR→XLSX
   - 結合: MD→XLSX→MD round-trip(IR レベルで等価)
   - 結合: XLSX→MD→XLSX round-trip(IR レベルで等価)
   - フィクスチャ: 要求×3、仕様×7、未知属性あり、空欄あり、日本語あり
9. **README.md** — インストール、CLI 使用例、MD/Excel 仕様、運用ワークフロー(spec.md の手順1-7との対応)を記載

## 将来フェーズ(参考、今は実装しない)

- Phase 2: USDM 空雛形生成コマンド `usdm init`、列定義の YAML 設定化(他PJ展開向け汎用化)、検証コマンド `usdm validate`
- Phase 3: AI 支援(対話ログや既存メモから USDM たたきを生成する補助コマンド)
- Phase 4: 複数シート/グループ対応、変更差分(MDとXLSX両方更新された時のマージ)

## 検証手順 (Phase 1 完了判定)

コンテナ内で:

1. `uv sync` で依存解決できる
2. `uv run pytest` で全テストグリーン(round-trip 含む)
3. `uv run usdm md2xlsx tests/fixtures/sample.md -o /tmp/out.xlsx` 成功 → Excel をホストで開いて目視 OK
4. ホストで Excel を編集(仕様を1行追加)→ コンテナにファイルを戻す → `uv run usdm xlsx2md /tmp/out.xlsx -o /tmp/out.md` 成功 → 追加した仕様が MD に反映されている
5. `uv run usdm md2xlsx /tmp/out.md -o /tmp/out2.xlsx && diff <(usdm xlsx2md /tmp/out.xlsx -o -) <(usdm xlsx2md /tmp/out2.xlsx -o -)` で差分なし
6. spec.md の進め方ステップ 1-7 が手元で一通り回せる

## Critical Files

- 新規: `.devcontainer/Dockerfile`, `.devcontainer/devcontainer.json`
- 新規: `src/usdm_excel/{model,md_parser,md_writer,xlsx_reader,xlsx_writer,cli}.py`
- 新規: `tests/test_roundtrip.py`, `tests/fixtures/sample.{md,xlsx}`
- 新規: `pyproject.toml`, `README.md`, `CLAUDE.md` (コンテナ内 Claude 向けの読み込み順ガイド)
- 新規: `docs/plans/phase1-mvp.md`, `docs/handoff.md`
- 既存参照: `spec.md` (背景), `.claude/settings.json` (model 設定)
