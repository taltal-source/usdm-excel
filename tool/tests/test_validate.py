from usdm_excel.model import Document, Requirement, Spec
from usdm_excel.validate import validate


def _make_doc(*reqs):
    return Document(title='テスト', requirements=list(reqs))


def _req(req_id, *spec_ids):
    specs = [Spec(id=s, text='仕様') for s in spec_ids]
    return Requirement(id=req_id, text='要求', specs=specs)


def test_valid_document():
    doc = _make_doc(
        _req('REQ-001', 'SPEC-001-01', 'SPEC-001-02'),
        _req('REQ-002', 'SPEC-002-01'),
    )
    assert validate(doc) == []


def test_no_requirements():
    doc = Document(title='空')
    issues = validate(doc)
    assert any(i.level == 'warning' for i in issues)


def test_duplicate_req_id():
    doc = _make_doc(_req('REQ-001', 'SPEC-001-01'), _req('REQ-001', 'SPEC-002-01'))
    errors = [i for i in validate(doc) if i.level == 'error']
    assert any('REQ-001' in i.message and '重複' in i.message for i in errors)


def test_invalid_req_id():
    doc = _make_doc(_req('REQ-BAD', 'SPEC-001-01'))
    errors = [i for i in validate(doc) if i.level == 'error']
    assert any('REQ-BAD' in i.message for i in errors)


def test_duplicate_spec_id():
    req1 = _req('REQ-001', 'SPEC-001-01')
    req2 = _req('REQ-002', 'SPEC-001-01')
    doc = _make_doc(req1, req2)
    errors = [i for i in validate(doc) if i.level == 'error']
    assert any('SPEC-001-01' in i.message and '重複' in i.message for i in errors)


def test_invalid_spec_id():
    doc = _make_doc(_req('REQ-001', 'SPEC-BAD'))
    errors = [i for i in validate(doc) if i.level == 'error']
    assert any('SPEC-BAD' in i.message for i in errors)


def test_req_without_specs():
    doc = _make_doc(Requirement(id='REQ-001', text='要求'))
    warnings = [i for i in validate(doc) if i.level == 'warning']
    assert any('REQ-001' in i.message for i in warnings)
