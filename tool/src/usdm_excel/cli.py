import argparse
import datetime
import sys
from pathlib import Path

from . import md_parser, md_writer, xlsx_reader, xlsx_writer
from .model import Document
from .validate import validate


def cmd_md2xlsx(args: argparse.Namespace) -> int:
    src = Path(args.input)
    dst = Path(args.output) if args.output else src.with_suffix('.xlsx')
    doc = md_parser.parse(src.read_text(encoding='utf-8'))
    xlsx_writer.write(doc, dst)
    print(f'書き出し完了: {dst}')
    if args.check:
        return _check_roundtrip_md(src, dst)
    return 0


def cmd_xlsx2md(args: argparse.Namespace) -> int:
    src = Path(args.input)
    dst = Path(args.output) if args.output else src.with_suffix('.md')
    doc = xlsx_reader.read(src)
    text = md_writer.write(doc)
    dst.write_text(text, encoding='utf-8')
    print(f'書き出し完了: {dst}')
    if args.check:
        return _check_roundtrip_xlsx(src, dst)
    return 0


def _check_roundtrip_md(md_path: Path, xlsx_path: Path) -> int:
    """MD → XLSX → MD の往復で IR が同一かチェック"""
    doc_orig = md_parser.parse(md_path.read_text(encoding='utf-8'))
    doc_back = xlsx_reader.read(xlsx_path)
    diffs = _diff_docs(doc_orig, doc_back)
    if diffs:
        print('⚠️  round-trip 差分あり:', file=sys.stderr)
        for d in diffs:
            print(f'  {d}', file=sys.stderr)
        return 1
    print('round-trip OK')
    return 0


def _check_roundtrip_xlsx(xlsx_path: Path, md_path: Path) -> int:
    """XLSX → MD → XLSX の往復で IR が同一かチェック"""
    doc_orig = xlsx_reader.read(xlsx_path)
    doc_back = md_parser.parse(md_path.read_text(encoding='utf-8'))
    diffs = _diff_docs(doc_orig, doc_back)
    if diffs:
        print('⚠️  round-trip 差分あり:', file=sys.stderr)
        for d in diffs:
            print(f'  {d}', file=sys.stderr)
        return 1
    print('round-trip OK')
    return 0


def _diff_docs(a: Document, b: Document) -> list[str]:
    diffs: list[str] = []
    if a.title != b.title:
        diffs.append(f'title: {a.title!r} != {b.title!r}')
    if len(a.requirements) != len(b.requirements):
        diffs.append(f'大要求数: {len(a.requirements)} != {len(b.requirements)}')
        return diffs
    for ra, rb in zip(a.requirements, b.requirements):
        prefix = f'[{ra.id}]'
        for attr in ('id', 'text', 'background'):
            va, vb = getattr(ra, attr), getattr(rb, attr)
            if va != vb:
                diffs.append(f'{prefix} {attr}: {va!r} != {vb!r}')
        if ra.user_story != rb.user_story:
            diffs.append(f'{prefix} user_story: {ra.user_story!r} != {rb.user_story!r}')
        if len(ra.sub_requirements) != len(rb.sub_requirements):
            diffs.append(f'{prefix} 小要求数: {len(ra.sub_requirements)} != {len(rb.sub_requirements)}')
            continue
        for sra, srb in zip(ra.sub_requirements, rb.sub_requirements):
            srprefix = f'{prefix}[{sra.id}]'
            for attr in ('id', 'text', 'reason', 'description'):
                va, vb = getattr(sra, attr), getattr(srb, attr)
                if va != vb:
                    diffs.append(f'{srprefix} {attr}: {va!r} != {vb!r}')
            if len(sra.specs) != len(srb.specs):
                diffs.append(f'{srprefix} 仕様数: {len(sra.specs)} != {len(srb.specs)}')
                continue
            for sa, sb in zip(sra.specs, srb.specs):
                for attr in ('id', 'text', 'confirm'):
                    va, vb = getattr(sa, attr), getattr(sb, attr)
                    if va != vb:
                        diffs.append(f'{srprefix}[{sa.id}] {attr}: {va!r} != {vb!r}')
    return diffs


_INIT_TEMPLATE = """\
# {title}

> meta:
> - version: 0.1
> - updated: {today}

## REQ-001 大要求テキストをここに入力

- **背景**: 背景をここに入力
- **ユーザーストーリー**:
  1. ユーザーが○○する
  2. システムが××する

### REQ-001-01 小要求テキストをここに入力

- **理由**: 理由をここに入力
- **説明**: 補足説明をここに入力

#### 仕様

- **SPEC-001-01-01** 仕様テキストをここに入力
  - 確認方法: 手動確認
"""


def cmd_init(args: argparse.Namespace) -> int:
    dst = Path(args.output)
    if dst.exists() and not args.force:
        print(f'ファイルが既に存在します: {dst}  (上書きするには --force)', file=sys.stderr)
        return 1
    title = args.title or dst.stem
    today = datetime.date.today().isoformat()
    dst.write_text(_INIT_TEMPLATE.format(title=title, today=today), encoding='utf-8')
    print(f'作成完了: {dst}')
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    src = Path(args.input)
    suffix = src.suffix.lower()
    if suffix == '.md':
        doc = md_parser.parse(src.read_text(encoding='utf-8'))
    elif suffix in ('.xlsx', '.xls'):
        doc = xlsx_reader.read(src)
    else:
        print(f'対応していないファイル形式です: {suffix}', file=sys.stderr)
        return 1

    issues = validate(doc)
    errors = [i for i in issues if i.level == 'error']
    warnings = [i for i in issues if i.level == 'warning']

    for issue in issues:
        print(issue)

    if not issues:
        print('問題なし')

    summary = []
    if errors:
        summary.append(f'{len(errors)} エラー')
    if warnings:
        summary.append(f'{len(warnings)} 警告')
    if summary:
        print('---')
        print(', '.join(summary))

    return 1 if errors else 0


def main() -> None:
    parser = argparse.ArgumentParser(
        prog='usdm',
        description='USDM Markdown ↔ Excel 変換ツール',
    )
    sub = parser.add_subparsers(dest='command', required=True)

    p_md2xlsx = sub.add_parser('md2xlsx', help='Markdown を Excel に変換')
    p_md2xlsx.add_argument('input', help='入力 .md ファイル')
    p_md2xlsx.add_argument('-o', '--output', help='出力 .xlsx ファイル (省略時: 入力と同名)')
    p_md2xlsx.add_argument('--check', action='store_true', help='round-trip 検証')

    p_xlsx2md = sub.add_parser('xlsx2md', help='Excel を Markdown に変換')
    p_xlsx2md.add_argument('input', help='入力 .xlsx ファイル')
    p_xlsx2md.add_argument('-o', '--output', help='出力 .md ファイル (省略時: 入力と同名)')
    p_xlsx2md.add_argument('--check', action='store_true', help='round-trip 検証')

    p_init = sub.add_parser('init', help='USDM 雛形 Markdown を生成')
    p_init.add_argument('output', nargs='?', default='requirements.md', help='出力 .md ファイル (デフォルト: requirements.md)')
    p_init.add_argument('-t', '--title', help='ドキュメントタイトル (省略時: ファイル名)')
    p_init.add_argument('--force', action='store_true', help='既存ファイルを上書き')

    p_validate = sub.add_parser('validate', help='USDM ファイルを検証')
    p_validate.add_argument('input', help='検証する .md または .xlsx ファイル')

    args = parser.parse_args()
    if args.command == 'md2xlsx':
        sys.exit(cmd_md2xlsx(args))
    elif args.command == 'xlsx2md':
        sys.exit(cmd_xlsx2md(args))
    elif args.command == 'init':
        sys.exit(cmd_init(args))
    elif args.command == 'validate':
        sys.exit(cmd_validate(args))
