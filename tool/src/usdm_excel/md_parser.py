import re
from .model import Document, Requirement, Spec

_TITLE = re.compile(r'^#\s+(.+)$')
_META_START = re.compile(r'^>\s*meta:$')
_META_ITEM = re.compile(r'^>\s*-\s+(\S+?):\s+(.*)$')
_REQ = re.compile(r'^##\s+(REQ-\S+)\s+(.+)$')
_ATTR = re.compile(r'^-\s+\*\*(.+?)\*\*:\s*(.*)$')
_SPEC_SECTION = re.compile(r'^###\s+仕様$')
_SPEC = re.compile(r'^-\s+\*\*(SPEC-\S+)\*\*\s+(.*)$')
_SPEC_ATTR = re.compile(r'^  -\s+(.+?):\s+(.*)$')

_REQ_ATTR_MAP = {'理由': 'reason', '説明': 'description'}
_SPEC_ATTR_MAP = {'確認方法': 'confirm'}


def parse(text: str) -> Document:
    doc = Document(title='')
    cur_req: Requirement | None = None
    cur_spec: Spec | None = None
    in_specs = False
    in_meta = False

    for line in text.splitlines():
        if m := _TITLE.match(line):
            doc.title = m.group(1).strip()
            continue

        if m := _META_START.match(line):
            in_meta = True
            continue

        if in_meta:
            if m := _META_ITEM.match(line):
                doc.meta[m.group(1)] = m.group(2)
                continue
            if not line.startswith('>'):
                in_meta = False

        if m := _REQ.match(line):
            cur_req = Requirement(id=m.group(1), text=m.group(2).strip())
            doc.requirements.append(cur_req)
            cur_spec = None
            in_specs = False
            continue

        if cur_req is None:
            continue

        if _SPEC_SECTION.match(line):
            in_specs = True
            continue

        if in_specs:
            if m := _SPEC.match(line):
                cur_spec = Spec(id=m.group(1), text=m.group(2).strip())
                cur_req.specs.append(cur_spec)
                continue
            if cur_spec and (m := _SPEC_ATTR.match(line)):
                key, val = m.group(1).strip(), m.group(2).strip()
                mapped = _SPEC_ATTR_MAP.get(key)
                if mapped == 'confirm':
                    cur_spec.confirm = val
                else:
                    cur_spec.extras[key] = val
                continue
        else:
            if m := _ATTR.match(line):
                key, val = m.group(1).strip(), m.group(2).strip()
                mapped = _REQ_ATTR_MAP.get(key)
                if mapped == 'reason':
                    cur_req.reason = val
                elif mapped == 'description':
                    cur_req.description = val
                else:
                    cur_req.extras[key] = val
                continue

    return doc
