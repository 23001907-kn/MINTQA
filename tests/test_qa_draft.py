import json
import pytest
from pydantic import ValidationError
from src.schemas import KnowledgeFact
from src.qa_draft import QADraft,assess


def fixture_three():
    facts=[KnowledgeFact(fact_id='f1',subject_id='Q1',subject_vi='Tác phẩm',relation_id='P50',relation_vi='tác giả',object_id='Q2',object_vi='Nguyễn A'),
           KnowledgeFact(fact_id='f2',subject_id='Q2',subject_vi='Nguyễn A',relation_id='P20',relation_vi='nơi mất',object_id='Q3',object_vi='Huế'),
           KnowledgeFact(fact_id='f3',subject_id='Q3',subject_vi='Huế',relation_id='P17',relation_vi='quốc gia',object_id='Q4',object_vi='Việt Nam')]
    return {f.fact_id:f for f in facts}

def chain(n=2):
    return {'chain_id':'chain_fixture','num_hops':n,'fact_ids':['f1','f2','f3'][:n], 'entity_path':['Q1','Q2','Q3','Q4'][:n+1], 'relation_path':['P50','P20','P17'][:n], 'answer_entity_id':['Q3','Q4'][n-2], 'temporal_compatibility':'NOT_REQUIRED'}

def test_two_hops_and_intermediate_answer():
    reason,d=assess(chain(),fixture_three(),set(),{})
    assert reason is None and d.intermediate_answers==['Nguyễn A','Huế']
    assert d.answer=='Huế' and d.final_answer_id_or_literal=={'kind':'entity','value':'Q3'}
    assert 'Nguyễn A' not in d.question and len(d.subquestions)==2

def test_three_hops():
    reason,d=assess(chain(3),fixture_three(),set(),{})
    assert reason is None and d.intermediate_answers==['Nguyễn A','Huế','Việt Nam']
    assert d.answer=='Việt Nam' and len(d.subquestions)==3

def test_conflict_and_direction():
    assert assess(chain(),fixture_three(),{'f2'}, {})[0]=='known_contradiction'
    c=chain();c['entity_path'][1]='Q9'
    assert assess(c,fixture_three(),set(),{})[0]=='invalid_direction_or_endpoint'

def test_missing_evidence_and_ambiguity():
    c=chain();c['possible_multiple_answers']=True
    _,d=assess(c,fixture_three(),set(),{})
    assert 'INSUFFICIENT_OR_AMBIGUOUS_EVIDENCE' in d.warning_reasons
    assert d.answer_ambiguity_status=='MULTIPLE_OBSERVED'

def test_schema_projection_and_no_gold():
    _,d=assess(chain(),fixture_three(),set(),{})
    sample,metadata=d.to_pending_sample()
    assert sample.review_status=='pending' and metadata['review_status']=='DRAFT_UNVERIFIED'
    assert metadata['evidence_status']==['NO_EVIDENCE','NO_EVIDENCE']
    with pytest.raises(ValidationError): QADraft.model_validate({**d.model_dump(),'gold_eligible':True})
    with pytest.raises(ValidationError): QADraft.model_validate({**d.model_dump(),'released':True})

def test_unicode_and_reproducible_serialization():
    _,a=assess(chain(),fixture_three(),set(),{}); _,b=assess(chain(),fixture_three(),set(),{})
    encode=lambda d:json.dumps(d.model_dump(mode='json'),ensure_ascii=False,sort_keys=True,separators=(',',':'))
    assert encode(a)==encode(b) and 'Huế' in encode(a)
    assert QADraft.model_validate_json(encode(a))==a

def test_shortcut_rejected():
    c=chain();c['structural_shortcut']=True
    assert assess(c,fixture_three(),set(),{})[0]=='structural_shortcut'


def test_deduplication():
    from src.phase04b import is_duplicate
    _,d=assess(chain(),fixture_three(),set(),{})
    assert not is_duplicate(d,set())
    assert is_duplicate(d,{(d.question.casefold(),d.answer.casefold())})
