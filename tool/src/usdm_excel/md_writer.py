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
        if req.reason:
            lines.append(f'- **理由**: {req.reason}')
        if req.description:
            lines.append(f'- **説明**: {req.description}')
        for k, v in req.extras.items():
            lines.append(f'- **{k}**: {v}')
        if req.specs:
            lines.append('')
            lines.append('### 仕様')
            lines.append('')
            for spec in req.specs:
                lines.append(f'- **{spec.id}** {spec.text}')
                if spec.confirm:
                    lines.append(f'  - 確認方法: {spec.confirm}')
                for k, v in spec.extras.items():
                    lines.append(f'  - {k}: {v}')

    lines.append('')
    return '\n'.join(lines)
