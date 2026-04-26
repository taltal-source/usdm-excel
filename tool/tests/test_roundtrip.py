"""
MD → XLSX → MD および XLSX → MD → XLSX の往復で IR が等価であることを検証する。
"""
from usdm_excel import md_parser, md_writer, xlsx_reader, xlsx_writer


def _docs_equal(a, b) -> list[str]:
    diffs: list[str] = []
    if a.title != b.title:
        diffs.append(f'title: {a.title!r} vs {b.title!r}')
    if a.meta != b.meta:
        diffs.append(f'meta: {a.meta!r} vs {b.meta!r}')
    if len(a.requirements) != len(b.requirements):
        diffs.append(f'大要求数: {len(a.requirements)} vs {len(b.requirements)}')
        return diffs
    for ra, rb in zip(a.requirements, b.requirements):
        prefix = ra.id
        for attr in ('id', 'text', 'background'):
            va, vb = getattr(ra, attr), getattr(rb, attr)
            if va != vb:
                diffs.append(f'{prefix}.{attr}: {va!r} vs {vb!r}')
        if ra.user_story != rb.user_story:
            diffs.append(f'{prefix}.user_story: {ra.user_story!r} vs {rb.user_story!r}')
        if len(ra.sub_requirements) != len(rb.sub_requirements):
            diffs.append(f'{prefix} 小要求数: {len(ra.sub_requirements)} vs {len(rb.sub_requirements)}')
            continue
        for sra, srb in zip(ra.sub_requirements, rb.sub_requirements):
            srprefix = f'{prefix}[{sra.id}]'
            for attr in ('id', 'text', 'reason', 'description'):
                va, vb = getattr(sra, attr), getattr(srb, attr)
                if va != vb:
                    diffs.append(f'{srprefix}.{attr}: {va!r} vs {vb!r}')
            if len(sra.specs) != len(srb.specs):
                diffs.append(f'{srprefix} 仕様数: {len(sra.specs)} vs {len(srb.specs)}')
                continue
            for sa, sb in zip(sra.specs, srb.specs):
                for attr in ('id', 'text', 'confirm'):
                    va, vb = getattr(sa, attr), getattr(sb, attr)
                    if va != vb:
                        diffs.append(f'{srprefix}[{sa.id}].{attr}: {va!r} vs {vb!r}')
    return diffs


def test_md_to_xlsx_to_md(sample_md_text, tmp_path):
    """MD → XLSX → MD の往復で IR が一致する"""
    doc_orig = md_parser.parse(sample_md_text)

    xlsx_path = tmp_path / 'rt.xlsx'
    xlsx_writer.write(doc_orig, xlsx_path)

    doc_back = xlsx_reader.read(xlsx_path)

    diffs = _docs_equal(doc_orig, doc_back)
    assert not diffs, 'MD→XLSX→MD 差分:\n' + '\n'.join(diffs)


def test_xlsx_to_md_to_xlsx(sample_xlsx_path, tmp_path):
    """XLSX → MD → XLSX の往復で IR が一致する"""
    doc_orig = xlsx_reader.read(sample_xlsx_path)

    md_path = tmp_path / 'rt.md'
    md_path.write_text(md_writer.write(doc_orig), encoding='utf-8')

    doc_back = md_parser.parse(md_path.read_text(encoding='utf-8'))

    diffs = _docs_equal(doc_orig, doc_back)
    assert not diffs, 'XLSX→MD→XLSX 差分:\n' + '\n'.join(diffs)


def test_md_roundtrip_is_stable(sample_md_text, tmp_path):
    """MD → write → parse が冪等"""
    doc1 = md_parser.parse(sample_md_text)
    text1 = md_writer.write(doc1)
    doc2 = md_parser.parse(text1)
    text2 = md_writer.write(doc2)
    assert text1 == text2, 'MD write は冪等であるべき'
