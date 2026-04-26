from usdm_excel.model import Document, Requirement, SubRequirement, Spec
from usdm_excel.validate import validate


def _spec(spec_id: str) -> Spec:
    return Spec(id=spec_id, text='仕様テキスト')


def _subreq(subreq_id: str, *spec_ids: str) -> SubRequirement:
    return SubRequirement(id=subreq_id, text='小要求テキスト', specs=[_spec(s) for s in spec_ids])


def _req(req_id: str, *subreq_ids_with_specs) -> Requirement:
    return Requirement(id=req_id, text='大要求テキスト', sub_requirements=list(subreq_ids_with_specs))


def test_valid_document():
    doc = Document(title='テスト', requirements=[
        _req('REQ-001',
             _subreq('REQ-001-01', 'SPEC-001-01-01', 'SPEC-001-01-02'),
             _subreq('REQ-001-02', 'SPEC-001-02-01')),
        _req('REQ-002',
             _subreq('REQ-002-01', 'SPEC-002-01-01')),
    ])
    issues = validate(doc)
    errors = [i for i in issues if i.level == 'error']
    assert errors == []


def test_no_requirements():
    doc = Document(title='空')
    issues = validate(doc)
    assert any(i.level == 'warning' for i in issues)


def test_duplicate_req_id():
    doc = Document(title='テスト', requirements=[
        _req('REQ-001', _subreq('REQ-001-01', 'SPEC-001-01-01')),
        _req('REQ-001', _subreq('REQ-001-01', 'SPEC-001-01-01')),
    ])
    errors = [i for i in validate(doc) if i.level == 'error']
    assert any('REQ-001' in i.message and '重複' in i.message for i in errors)


def test_invalid_req_id():
    doc = Document(title='テスト', requirements=[
        _req('REQ-BAD', _subreq('REQ-BAD-01', 'SPEC-BAD-01-01')),
    ])
    errors = [i for i in validate(doc) if i.level == 'error']
    assert any('REQ-BAD' in i.message for i in errors)


def test_invalid_subreq_id():
    doc = Document(title='テスト', requirements=[
        _req('REQ-001', _subreq('REQ-BAD', 'SPEC-001-BAD-01')),
    ])
    errors = [i for i in validate(doc) if i.level == 'error']
    assert any('REQ-BAD' in i.message for i in errors)


def test_subreq_parent_mismatch():
    doc = Document(title='テスト', requirements=[
        _req('REQ-001', _subreq('REQ-002-01', 'SPEC-002-01-01')),
    ])
    errors = [i for i in validate(doc) if i.level == 'error']
    assert any('REQ-002-01' in i.message and '一致しません' in i.message for i in errors)


def test_invalid_spec_id():
    doc = Document(title='テスト', requirements=[
        _req('REQ-001', _subreq('REQ-001-01', 'SPEC-BAD')),
    ])
    errors = [i for i in validate(doc) if i.level == 'error']
    assert any('SPEC-BAD' in i.message for i in errors)


def test_spec_parent_mismatch():
    doc = Document(title='テスト', requirements=[
        _req('REQ-001', _subreq('REQ-001-01', 'SPEC-002-01-01')),
    ])
    errors = [i for i in validate(doc) if i.level == 'error']
    assert any('SPEC-002-01-01' in i.message and '一致しません' in i.message for i in errors)


def test_duplicate_spec_id():
    doc = Document(title='テスト', requirements=[
        _req('REQ-001',
             _subreq('REQ-001-01', 'SPEC-001-01-01'),
             _subreq('REQ-001-02', 'SPEC-001-01-01')),
    ])
    errors = [i for i in validate(doc) if i.level == 'error']
    assert any('SPEC-001-01-01' in i.message and '重複' in i.message for i in errors)


def test_subreq_without_specs():
    doc = Document(title='テスト', requirements=[
        _req('REQ-001', SubRequirement(id='REQ-001-01', text='小要求')),
    ])
    warnings = [i for i in validate(doc) if i.level == 'warning']
    assert any('REQ-001-01' in i.message for i in warnings)
