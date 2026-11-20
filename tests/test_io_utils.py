from src.io_utils import read_csv, read_jsonl, write_csv, write_jsonl
from src.schemas import KnowledgeFact, QASample


def test_jsonl_unicode_and_optional(tmp_path):
    sample = QASample(sample_id='s', question_vi='Thủ đô là gì?', answer_vi='Hà Nội', num_hops=1, chain_id='c')
    path = tmp_path / 'samples.jsonl'
    write_jsonl(path, [sample])
    assert 'Hà Nội' in path.read_text(encoding='utf-8')
    assert read_jsonl(path, QASample) == [sample]


def test_csv_roundtrip(tmp_path):
    fact = KnowledgeFact(fact_id='f', subject_id='Q1', subject_vi='Việt Nam', relation_id='P1', relation_vi='thành lập', object_vi='1945')
    path = tmp_path / 'facts.csv'
    write_csv(path, [fact], KnowledgeFact)
    assert 'Việt Nam' in path.read_text(encoding='utf-8')
    assert read_csv(path, KnowledgeFact) == [fact]
