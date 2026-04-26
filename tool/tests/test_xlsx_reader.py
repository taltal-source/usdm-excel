from usdm_excel import xlsx_reader


def test_title(sample_xlsx_path):
    doc = xlsx_reader.read(sample_xlsx_path)
    assert doc.title == '新事業管理システム 要件定義'


def test_meta(sample_xlsx_path):
    doc = xlsx_reader.read(sample_xlsx_path)
    assert doc.meta.get('version') == '0.1'
    assert doc.meta.get('updated') == '2026-04-26'


def test_requirement_count(sample_xlsx_path):
    doc = xlsx_reader.read(sample_xlsx_path)
    assert len(doc.requirements) == 2


def test_requirement_fields(sample_xlsx_path):
    doc = xlsx_reader.read(sample_xlsx_path)
    req = doc.requirements[0]
    assert req.id == 'REQ-001'
    assert req.text == 'ユーザ認証ができること'
    assert req.background is not None
    assert len(req.user_story) == 3


def test_sub_requirement_count(sample_xlsx_path):
    doc = xlsx_reader.read(sample_xlsx_path)
    assert len(doc.requirements[0].sub_requirements) == 2
    assert len(doc.requirements[1].sub_requirements) == 2


def test_spec_count(sample_xlsx_path):
    doc = xlsx_reader.read(sample_xlsx_path)
    assert len(doc.requirements[0].sub_requirements[0].specs) == 2


def test_spec_fields(sample_xlsx_path):
    doc = xlsx_reader.read(sample_xlsx_path)
    spec = doc.requirements[0].sub_requirements[0].specs[0]
    assert spec.id == 'SPEC-001-01-01'
    assert spec.confirm == 'E2Eテスト'
