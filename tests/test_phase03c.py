import pytest
from src.evidence_index import make_index_entry
from src.review_import import validate_record,append_new_history,qa_eligible
from src.schemas import KnowledgeFact,FactChain


def test_evidence_infobox_and_unrelated():
    f=KnowledgeFact(fact_id='f',subject_id='Q1',subject_vi='A',relation_id='P50',relation_vi='author',object_id='Q2',object_vi='Nguyen Du',statement_id='s')
    page={'title':'A','content':'| tac gia = Nguyen Du','revision_id':2,'revision_timestamp':'2024-01-01T00:00:00Z'}
    assert make_index_entry(f,page)['evidence_status']=='AMBIGUOUS_EVIDENCE'
    page['content']='| t\u00e1c gi\u1ea3 = [[Nguyen Du]]'
    row=make_index_entry(f,page)
    assert row['evidence_status']=='RELATION_SUPPORT_CANDIDATE' and row['source_revision_id']==2
    assert make_index_entry(f,None)['evidence_status']=='NO_EVIDENCE'


def test_manual_review_validation(tmp_path):
    f=KnowledgeFact(fact_id='f',subject_id='Q1',subject_vi='A',relation_id='P50',relation_vi='r',object_id='Q2',object_vi='B')
    c=FactChain(chain_id='c',num_hops=1,fact_ids=['f'],entity_path=['Q1','Q2'],start_entity_id='Q1',answer_entity_id='Q2')
    row={'review_id':'r','target_type':'fact','fact_id':'f','reviewer_id':'r1','decision':'APPROVED','reviewed_at':'2024-01-01T00:00:00Z','source_reference_ids':['e'],'rationale':'checked','review_version':'1'}
    evidence={'e':{'fact_id':'f','source_revision_id':1,'source_url':'https://vi.wikipedia.org/wiki/A?oldid=1','evidence_passage':'text'}}
    assert validate_record(row,{'f':f},{'c':c},evidence,[])
    for field in ('reviewer_id','reviewed_at'):
        with pytest.raises(ValueError): validate_record({**row,field:''},{'f':f},{'c':c},evidence,[])
    with pytest.raises(ValueError): validate_record({**row,'source_reference_ids':['missing']},{'f':f},{'c':c},evidence,[])
    with pytest.raises(ValueError): validate_record({**row,'target_type':'chain','chain_id':'c','semantic_approval':True},{'f':f},{'c':c},evidence,[])
    append_new_history(tmp_path/'r.jsonl',[row],{'f':f},{'c':c},evidence)
    with pytest.raises(FileExistsError): append_new_history(tmp_path/'r.jsonl',[row],{'f':f},{'c':c},evidence)
    assert not qa_eligible(c,[row])


def test_decision_history_and_revision_validation(tmp_path):
    f=KnowledgeFact(fact_id='f',subject_id='Q1',subject_vi='A',relation_id='P50',relation_vi='r',object_id='Q2',object_vi='B')
    c=FactChain(chain_id='c',num_hops=1,fact_ids=['f'],entity_path=['Q1','Q2'],start_entity_id='Q1',answer_entity_id='Q2')
    evidence={'e':{'fact_id':'f','source_revision_id':1,'source_url':'https://vi.wikipedia.org/wiki/A?oldid=1','evidence_passage':'text'}}
    row={'review_id':'r','target_type':'fact','fact_id':'f','reviewer_id':'person','decision':'APPROVED','reviewed_at':'2024-01-01T00:00:00Z','source_reference_ids':['e'],'rationale':'checked','review_version':'1'}
    with pytest.raises(ValueError): validate_record({**row,'review_id':'r2'}, {'f':f},{'c':c},evidence,[row])
    with pytest.raises(ValueError): validate_record(row,{'f':f},{'c':c},{'e':{**evidence['e'],'source_url':'https://vi.wikipedia.org/wiki/A?oldid=2'}},[])
    reject={**row,'review_id':'r2','decision':'NEEDS_CONTEXT','source_reference_ids':[],'review_version':'2'}
    assert validate_record(reject,{'f':f},{'c':c},evidence,[row])
    approved_chain={**row,'review_id':'r3','target_type':'chain','chain_id':'c','semantic_approval':True}
    assert validate_record(approved_chain,{'f':f},{'c':c},evidence,[row])
    with pytest.raises(ValueError): validate_record(approved_chain,{'f':f},{'c':c},evidence,[row,reject])
