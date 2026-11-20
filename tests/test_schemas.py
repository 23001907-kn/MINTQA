from datetime import datetime
import pytest
from pydantic import ValidationError
from src.schemas import FactChain, KnowledgeFact, QASample, ValidationRecord, validate_chain_references


def fact(**changes):
    data = dict(fact_id='f1', subject_id='Q1', subject_vi='Hà Nội', relation_id='P1', relation_vi='nằm tại', object_id='Q2', object_vi='Việt Nam')
    data.update(changes)
    return KnowledgeFact(**data)


def test_fact_and_evidence():
    assert fact().evidence_status == 'missing'
    assert fact(object_id=None, object_vi='1945').object_id is None
    with pytest.raises(ValidationError):
        fact(subject_vi='  ')
    with pytest.raises(ValidationError):
        fact(evidence_status='verified')
    assert fact(evidence_status='verified', source_url='https://example.org', source_language='vi', source_type='article', retrieved_at=datetime(2024, 1, 1)).evidence_status == 'verified'


def test_chain_and_references():
    chain = FactChain(chain_id='c', num_hops=1, fact_ids=['f1'], entity_path=['Q1', 'Q2'], start_entity_id='Q1', answer_entity_id='Q2')
    validate_chain_references(chain, [fact()])
    with pytest.raises(ValueError):
        validate_chain_references(chain, [])
    with pytest.raises(ValueError):
        validate_chain_references(chain, [fact(object_id='Q3')])
    literal = chain.model_copy(update={'entity_path': ['Q1', '1945'], 'answer_entity_id': None})
    validate_chain_references(literal, [fact(object_id=None, object_vi='1945')])
    with pytest.raises(ValidationError):
        FactChain(chain_id='c', num_hops=2, fact_ids=['f1'], entity_path=['Q1', 'Q2'], start_entity_id='Q1')
    with pytest.raises(ValidationError):
        FactChain(chain_id='c', num_hops=5, fact_ids=['a']*5, entity_path=['x']*6, start_entity_id='x')
    with pytest.raises(ValidationError):
        FactChain(chain_id='c', num_hops=1, fact_ids=['f1'], entity_path=['Q1', 'Q2'], start_entity_id='other')


def test_optional_fields_and_qa():
    sample = QASample(sample_id='s', question_vi='Năm nào?', answer_vi='1945', num_hops=1, chain_id='c')
    assert sample.answer_id is None and sample.split is None and sample.evidence_urls == []
    assert ValidationRecord(sample_id='s', validation_type='manual').reviewer is None
    with pytest.raises(ValidationError):
        QASample(sample_id='s', question_vi='Ai?', answer_vi='A', num_hops=1, chain_id='c', subquestions_vi=['Ai?'])
