import re
from dataclasses import dataclass

from .model import Document

_RE_REQ_ID = re.compile(r'^REQ-\d+$')
_RE_SUBREQ_ID = re.compile(r'^REQ-\d+-\d+$')
_RE_SPEC_ID = re.compile(r'^SPEC-\d+-\d+-\d+$')


@dataclass
class ValidationIssue:
    level: str  # 'error' | 'warning'
    message: str

    def __str__(self) -> str:
        mark = '[ERROR]' if self.level == 'error' else '[WARN] '
        return f'{mark} {self.message}'


def _req_num(req_id: str) -> str:
    return req_id.split('-')[1]


def _subreq_parent(subreq_id: str) -> str:
    parts = subreq_id.split('-')
    return f'{parts[0]}-{parts[1]}'


def _spec_parent(spec_id: str) -> str:
    # SPEC-NNN-MM-LL → REQ-NNN-MM
    parts = spec_id.split('-')
    return f'REQ-{parts[1]}-{parts[2]}'


def validate(doc: Document) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []

    if not doc.requirements:
        issues.append(ValidationIssue('warning', '大要求が1件もありません'))
        return issues

    seen_req_ids: set[str] = set()
    seen_subreq_ids: set[str] = set()
    seen_spec_ids: set[str] = set()

    for req in doc.requirements:
        if not _RE_REQ_ID.match(req.id):
            issues.append(ValidationIssue('error', f'{req.id}: 大要求IDの形式が不正です (REQ-NNN)'))
        if req.id in seen_req_ids:
            issues.append(ValidationIssue('error', f'{req.id}: 大要求IDが重複しています'))
        seen_req_ids.add(req.id)

        if not req.background:
            issues.append(ValidationIssue('warning', f'{req.id}: 背景が設定されていません'))
        if not req.user_story:
            issues.append(ValidationIssue('warning', f'{req.id}: ユーザーストーリーが設定されていません'))
        if not req.sub_requirements:
            issues.append(ValidationIssue('warning', f'{req.id}: 小要求が1件もありません'))

        for subreq in req.sub_requirements:
            if not _RE_SUBREQ_ID.match(subreq.id):
                issues.append(ValidationIssue('error', f'{subreq.id}: 小要求IDの形式が不正です (REQ-NNN-MM)'))
            elif _subreq_parent(subreq.id) != req.id:
                issues.append(ValidationIssue('error', f'{subreq.id}: 親大要求IDと一致しません (期待: {req.id})'))
            if subreq.id in seen_subreq_ids:
                issues.append(ValidationIssue('error', f'{subreq.id}: 小要求IDが重複しています'))
            seen_subreq_ids.add(subreq.id)

            if not subreq.reason:
                issues.append(ValidationIssue('warning', f'{subreq.id}: 理由が設定されていません'))
            if not subreq.specs:
                issues.append(ValidationIssue('warning', f'{subreq.id}: 仕様が1件もありません'))

            for spec in subreq.specs:
                if not _RE_SPEC_ID.match(spec.id):
                    issues.append(ValidationIssue('error', f'{spec.id}: 仕様IDの形式が不正です (SPEC-NNN-MM-LL)'))
                elif _spec_parent(spec.id) != subreq.id:
                    issues.append(ValidationIssue('error', f'{spec.id}: 親小要求IDと一致しません (期待: {subreq.id})'))
                if spec.id in seen_spec_ids:
                    issues.append(ValidationIssue('error', f'{spec.id}: 仕様IDが重複しています'))
                seen_spec_ids.add(spec.id)

    return issues
