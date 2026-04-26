import re
from pathlib import Path

from openpyxl import load_workbook

from .model import Document, Requirement, SubRequirement, Spec

_HEADER_KEYS = {'大要求ID', '大要求', '背景', 'ユーザーストーリー', '小要求ID', '小要求', '理由', '説明', '仕様ID', '仕様', '確認方法'}
_TITLE_PREFIX = 'タイトル:'
_META_PREFIX = 'meta:'
_STORY_LINE = re.compile(r'^\d+\.\s+(.+)$')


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

    title = Path(path).stem
    data_start = 0
    if rows and rows[0][0].startswith(_TITLE_PREFIX):
        title = rows[0][0].removeprefix(_TITLE_PREFIX).strip()
        data_start = 1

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
        raise ValueError(f"ヘッダ行が見つかりません。'大要求ID' 列が必要です: {path}")

    header = rows[header_row_idx]
    col = {name: i for i, name in enumerate(header) if name in _HEADER_KEYS}

    def get(row: list[str], key: str) -> str | None:
        i = col.get(key)
        if i is None or i >= len(row):
            return None
        return row[i] or None

    doc = Document(title=title, meta=meta)
    cur_req: Requirement | None = None
    cur_subreq: SubRequirement | None = None

    for row in rows[header_row_idx + 1:]:
        if not any(row):
            continue

        req_id = get(row, '大要求ID')
        subreq_id = get(row, '小要求ID')
        spec_id = get(row, '仕様ID')

        if req_id:
            story_raw = get(row, 'ユーザーストーリー') or ''
            user_story = []
            for line in story_raw.splitlines():
                line = line.strip()
                if m := _STORY_LINE.match(line):
                    user_story.append(m.group(1).strip())
                elif line:
                    user_story.append(line)
            cur_req = Requirement(
                id=req_id,
                text=get(row, '大要求') or '',
                background=get(row, '背景'),
                user_story=user_story,
            )
            doc.requirements.append(cur_req)
            cur_subreq = None
        elif subreq_id and cur_req is not None:
            cur_subreq = SubRequirement(
                id=subreq_id,
                text=get(row, '小要求') or '',
                reason=get(row, '理由'),
                description=get(row, '説明'),
            )
            cur_req.sub_requirements.append(cur_subreq)
        elif spec_id and cur_subreq is not None:
            cur_subreq.specs.append(Spec(
                id=spec_id,
                text=get(row, '仕様') or '',
                confirm=get(row, '確認方法'),
            ))

    return doc
