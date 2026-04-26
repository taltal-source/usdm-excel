import re
from .model import Document, Requirement, SubRequirement, Spec

_TITLE = re.compile(r'^#\s+(.+)$')
_META_START = re.compile(r'^>\s*meta:$')
_META_ITEM = re.compile(r'^>\s*-\s+(\S+?):\s+(.*)$')
_REQ = re.compile(r'^##\s+(REQ-\S+)\s+(.+)$')
_SUBREQ = re.compile(r'^###\s+(REQ-\S+)\s+(.+)$')
_SPEC_SECTION = re.compile(r'^####\s+仕様$')
_SPEC = re.compile(r'^-\s+\*\*(SPEC-\S+)\*\*\s+(.*)$')
_SPEC_ATTR = re.compile(r'^  -\s+(.+?):\s+(.*)$')
_ATTR = re.compile(r'^-\s+\*\*(.+?)\*\*:\s*(.*)$')
_STORY_ITEM = re.compile(r'^\s+\d+\.\s+(.+)$')

_SUBREQ_ATTR_MAP = {'理由': 'reason', '説明': 'description'}
_SPEC_ATTR_MAP = {'確認方法': 'confirm'}


def parse(text: str) -> Document:
    doc = Document(title='')
    cur_req: Requirement | None = None
    cur_subreq: SubRequirement | None = None
    cur_spec: Spec | None = None
    in_spec_section = False
    in_user_story = False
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

        # 大要求
        if m := _REQ.match(line):
            cur_req = Requirement(id=m.group(1), text=m.group(2).strip())
            doc.requirements.append(cur_req)
            cur_subreq = None
            cur_spec = None
            in_spec_section = False
            in_user_story = False
            continue

        if cur_req is None:
            continue

        # 小要求
        if m := _SUBREQ.match(line):
            cur_subreq = SubRequirement(id=m.group(1), text=m.group(2).strip())
            cur_req.sub_requirements.append(cur_subreq)
            cur_spec = None
            in_spec_section = False
            in_user_story = False
            continue

        # 仕様セクション
        if _SPEC_SECTION.match(line):
            in_spec_section = True
            in_user_story = False
            continue

        if in_spec_section:
            if m := _SPEC.match(line):
                cur_spec = Spec(id=m.group(1), text=m.group(2).strip())
                if cur_subreq is not None:
                    cur_subreq.specs.append(cur_spec)
                continue
            if cur_spec and (m := _SPEC_ATTR.match(line)):
                key, val = m.group(1).strip(), m.group(2).strip()
                if _SPEC_ATTR_MAP.get(key) == 'confirm':
                    cur_spec.confirm = val
                else:
                    cur_spec.extras[key] = val
            continue

        # 大要求の属性 (小要求未登場)
        if cur_subreq is None:
            if m := _ATTR.match(line):
                key, val = m.group(1).strip(), m.group(2).strip()
                if key == '背景':
                    cur_req.background = val
                    in_user_story = False
                elif key == 'ユーザーストーリー':
                    in_user_story = True
                else:
                    cur_req.extras[key] = val
                    in_user_story = False
                continue
            if in_user_story and (m := _STORY_ITEM.match(line)):
                cur_req.user_story.append(m.group(1).strip())
            continue

        # 小要求の属性
        if m := _ATTR.match(line):
            key, val = m.group(1).strip(), m.group(2).strip()
            mapped = _SUBREQ_ATTR_MAP.get(key)
            if mapped == 'reason':
                cur_subreq.reason = val
            elif mapped == 'description':
                cur_subreq.description = val
            else:
                cur_subreq.extras[key] = val

    return doc
