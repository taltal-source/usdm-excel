import re
from dataclasses import dataclass

from .model import Document

_RE_REQ_ID = re.compile(r'^REQ-\d+$')
_RE_SPEC_ID = re.compile(r'^SPEC-\d+-\d+$')


@dataclass
class ValidationIssue:
    level: str  # 'error' | 'warning'
    message: str

    def __str__(self) -> str:
        mark = '[ERROR]' if self.level == 'error' else '[WARN] '
        return f'{mark} {self.message}'


def validate(doc: Document) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []

    if not doc.requirements:
        issues.append(ValidationIssue('warning', '要求が1件もありません'))
        return issues

    seen_req_ids: set[str] = set()
    seen_spec_ids: set[str] = set()

    for req in doc.requirements:
        if not _RE_REQ_ID.match(req.id):
            issues.append(ValidationIssue('error', f'{req.id}: 要求IDの形式が不正です (REQ-NNN)'))
        if req.id in seen_req_ids:
            issues.append(ValidationIssue('error', f'{req.id}: 要求IDが重複しています'))
        seen_req_ids.add(req.id)

        if not req.specs:
            issues.append(ValidationIssue('warning', f'{req.id}: 仕様が1件もありません'))

        for spec in req.specs:
            if not _RE_SPEC_ID.match(spec.id):
                issues.append(ValidationIssue('error', f'{spec.id}: 仕様IDの形式が不正です (SPEC-NNN-NN)'))
            if spec.id in seen_spec_ids:
                issues.append(ValidationIssue('error', f'{spec.id}: 仕様IDが重複しています'))
            seen_spec_ids.add(spec.id)

    return issues
