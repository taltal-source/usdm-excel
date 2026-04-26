from .model import Document


def write(doc: Document) -> str:
    lines: list[str] = [f'# {doc.title}']

    if doc.meta:
        lines.append('')
        lines.append('> meta:')
        for k, v in doc.meta.items():
            lines.append(f'> - {k}: {v}')

    for req in doc.requirements:
        lines.append('')
        lines.append(f'## {req.id} {req.text}')
        lines.append('')
        if req.background:
            lines.append(f'- **背景**: {req.background}')
        for k, v in req.extras.items():
            lines.append(f'- **{k}**: {v}')
        if req.user_story:
            lines.append('- **ユーザーストーリー**:')
            for i, step in enumerate(req.user_story, start=1):
                lines.append(f'  {i}. {step}')

        for subreq in req.sub_requirements:
            lines.append('')
            lines.append(f'### {subreq.id} {subreq.text}')
            lines.append('')
            if subreq.reason:
                lines.append(f'- **理由**: {subreq.reason}')
            if subreq.description:
                lines.append(f'- **説明**: {subreq.description}')
            for k, v in subreq.extras.items():
                lines.append(f'- **{k}**: {v}')
            if subreq.specs:
                lines.append('')
                lines.append('#### 仕様')
                lines.append('')
                for spec in subreq.specs:
                    lines.append(f'- **{spec.id}** {spec.text}')
                    if spec.confirm:
                        lines.append(f'  - 確認方法: {spec.confirm}')
                    for k, v in spec.extras.items():
                        lines.append(f'  - {k}: {v}')

    lines.append('')
    return '\n'.join(lines)
