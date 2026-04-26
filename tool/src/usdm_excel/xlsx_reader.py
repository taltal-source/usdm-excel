from pathlib import Path

from openpyxl import load_workbook

from .model import Document, Requirement, Spec

_HEADER_KEYS = {'要求ID', '要求', '理由', '説明', '仕様ID', '仕様', '確認方法'}
_TITLE_PREFIX = 'タイトル:'
_META_PREFIX = 'meta:'


def read(path: str | Path) -> Document:
    wb = load_workbook(str(path), read_only=True, data_only=True)
    ws = wb.active

    rows = [
        [str(c).strip() if c is not None else '' for c in row]
        for row in ws.iter_rows(values_only=True)
    ]
    wb.close()

    if not rows:
        return Document(title=Path(path).stem)

    # タイトル行を検出 (1行目が "タイトル: ..." の場合)
    title = Path(path).stem
    data_start = 0
    if rows and rows[0][0].startswith(_TITLE_PREFIX):
        title = rows[0][0].removeprefix(_TITLE_PREFIX).strip()
        data_start = 1

    # メタデータ行とヘッダ行を検出
    meta: dict[str, str] = {}
    header_row_idx = None
    for i in range(data_start, len(rows)):
        first = rows[i][0]
        if first.startswith(_META_PREFIX):
            content = first.removeprefix(_META_PREFIX).strip()
            if ': ' in content:
                k, v = content.split(': ', 1)
                meta[k.strip()] = v.strip()
        elif any(c in _HEADER_KEYS for c in rows[i]):
            header_row_idx = i
            break

    if header_row_idx is None:
        raise ValueError(f"ヘッダ行が見つかりません。'要求ID' 列が必要です: {path}")

    header = rows[header_row_idx]
    col = {name: i for i, name in enumerate(header) if name in _HEADER_KEYS}

    def get(row: list[str], key: str) -> str | None:
        i = col.get(key)
        if i is None or i >= len(row):
            return None
        return row[i] or None

    doc = Document(title=title, meta=meta)
    cur_req: Requirement | None = None

    for row in rows[header_row_idx + 1:]:
        if not any(row):
            continue
        req_id = get(row, '要求ID')
        spec_id = get(row, '仕様ID')

        if req_id:
            cur_req = Requirement(
                id=req_id,
                text=get(row, '要求') or '',
                reason=get(row, '理由'),
                description=get(row, '説明'),
            )
            doc.requirements.append(cur_req)
        elif spec_id and cur_req is not None:
            cur_req.specs.append(Spec(
                id=spec_id,
                text=get(row, '仕様') or '',
                confirm=get(row, '確認方法'),
            ))

    return doc
