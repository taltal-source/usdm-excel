from usdm_excel import md_parser


def test_title(sample_md_text):
    doc = md_parser.parse(sample_md_text)
    assert doc.title == '新事業管理システム 要件定義'


def test_meta(sample_md_text):
    doc = md_parser.parse(sample_md_text)
    assert doc.meta['version'] == '0.1'
    assert doc.meta['updated'] == '2026-04-26'


def test_requirement_count(sample_md_text):
    doc = md_parser.parse(sample_md_text)
    assert len(doc.requirements) == 3


def test_requirement_fields(sample_md_text):
    doc = md_parser.parse(sample_md_text)
    req = doc.requirements[0]
    assert req.id == 'REQ-001'
    assert req.text == 'ユーザが認証できること'
    assert req.reason is not None
    assert req.description is not None


def test_spec_count(sample_md_text):
    doc = md_parser.parse(sample_md_text)
    assert len(doc.requirements[0].specs) == 3
    assert len(doc.requirements[1].specs) == 2
    assert len(doc.requirements[2].specs) == 2


def test_spec_fields(sample_md_text):
    doc = md_parser.parse(sample_md_text)
    spec = doc.requirements[0].specs[0]
    assert spec.id == 'SPEC-001-01'
    assert spec.confirm == 'E2Eテスト'


def test_empty_document():
    doc = md_parser.parse('')
    assert doc.title == ''
    assert doc.requirements == []


def test_requirement_without_specs():
    md = '# テスト\n\n## REQ-001 要求だけ\n\n- **理由**: 理由\n'
    doc = md_parser.parse(md)
    assert len(doc.requirements) == 1
    assert doc.requirements[0].specs == []
