import pytest
from pathlib import Path

FIXTURES_DIR = Path(__file__).parent / 'fixtures'


@pytest.fixture
def sample_md_path():
    return FIXTURES_DIR / 'sample.md'


@pytest.fixture
def sample_md_text(sample_md_path):
    return sample_md_path.read_text(encoding='utf-8')


@pytest.fixture
def sample_xlsx_path(tmp_path, sample_md_text):
    from usdm_excel import md_parser, xlsx_writer
    doc = md_parser.parse(sample_md_text)
    path = tmp_path / 'sample.xlsx'
    xlsx_writer.write(doc, path)
    return path
