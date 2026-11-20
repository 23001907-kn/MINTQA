from src.relation_evidence import extract_relation
from src.eligibility_policy import evaluate_reviewed_chain
from src.schemas import KnowledgeFact


def test_relation_prose_and_object_only():
    f=KnowledgeFact(fact_id='f',subject_id='Q1',subject_vi='Nguyen Du',relation_id='P19',relation_vi='r',object_id='Q2',object_vi='Ha Tinh',statement_id='s')
    page={'title':'A','revision_id':1,'revision_timestamp':'2024','content':'Nguyen Du sinh tai Ha Tinh'}
    # ASCII "tai" must not be mistaken for Vietnamese "tại".
    assert extract_relation(f,page,'2024')['evidence_status']=='AMBIGUOUS_EVIDENCE'
    page['content']='Nguyen Du sinh t\u1ea1i Ha Tinh.'
    assert extract_relation(f,page,'2024')['evidence_status']=='RELATION_SUPPORT_CANDIDATE'
    page['content']='Nguyen Du visited Ha Tinh.'
    assert extract_relation(f,page,'2024')['evidence_status']=='AMBIGUOUS_EVIDENCE'


def test_future_eligibility_is_opt_in():
    conditions=dict(facts_approved=True,provenance_complete=True,chain_approved=True,answer_acceptable=True,temporal_resolved=True,no_disqualifying_ambiguity=True)
    assert not evaluate_reviewed_chain(**conditions)
    assert evaluate_reviewed_chain(**conditions,release_permitted=True)
    assert not evaluate_reviewed_chain(**{**conditions,'temporal_resolved':False},release_permitted=True)


def test_potential_conflict_is_flagged():
    f=KnowledgeFact(fact_id='f',subject_id='Q1',subject_vi='Nguyen Du',relation_id='P19',relation_vi='r',object_id='Q2',object_vi='Ha Tinh',statement_id='s')
    page={'title':'A','revision_id':1,'revision_timestamp':'2024','content':'Nguyen Du sinh t\u1ea1i Ha Tinh.\nNguyen Du: Ha Noi l\u00e0 n\u01a1i sinh; xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx Ha Tinh.'}
    row=extract_relation(f,page,'2024')
    assert row['warnings'] and row['evidence_status']=='RELATION_SUPPORT_CANDIDATE'


def test_observed_endpoints_and_cycles():
    from src.phase03d import observed_endpoints
    from src.schemas import FactChain
    def f(n,a,b,p):
        return KnowledgeFact(fact_id=n,subject_id=a,subject_vi='A',relation_id=p,relation_vi='r',object_id=b,object_vi='B')
    facts=[f('f1','Q1','Q2','P50'),f('f2','Q2','Q3','P19'),f('f3','Q2','Q4','P19'),f('f4','Q2','Q1','P19')]
    chain=FactChain(chain_id='c',num_hops=2,fact_ids=['f1','f2'],entity_path=['Q1','Q2','Q3'],start_entity_id='Q1',answer_entity_id='Q3',relation_path=['P50','P19'])
    assert observed_endpoints(chain,facts)['endpoints']==['Q3','Q4']
    assert observed_endpoints(chain,facts,max_expansions=1)['status']=='TRUNCATED'
