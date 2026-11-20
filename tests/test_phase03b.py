from src.chain_temporal import classify_chain
from src.chain_sampling import sample
from src.chain_semantics import classify
from src.relation_semantics import lookup
from src.schemas import KnowledgeFact,FactChain


def fact(i,rel):
    return KnowledgeFact(fact_id='f'+str(i),subject_id='Q'+str(i),subject_vi='x',relation_id=rel,relation_vi='x',object_id='Q'+str(i+1),object_vi='x')


def test_relation_temporal_and_ambiguity():
    assert lookup('P50')['meaning']=='author' and lookup('P99999') is None
    assert classify_chain([fact(1,'P50'),fact(2,'P19')])['status']=='NOT_REQUIRED'
    assert classify_chain([fact(1,'P131'),fact(2,'P150')])['status']=='UNKNOWN'
    c=FactChain(chain_id='c',num_hops=2,fact_ids=['f1','f2'],entity_path=['Q1','Q2','Q3'],start_entity_id='Q1',answer_entity_id='Q3',relation_path=['P50','P19'])
    assert classify(c)[0]=='SEMANTICALLY_PLAUSIBLE'
    assert classify(c,True)[0]=='SEMANTICALLY_AMBIGUOUS'
    assert [x.chain_id for x in sample([c],seed=42)]==['c']


def test_seeded_sampling_caps_and_unknown_property():
    from src.schemas import FactChain
    cs=[FactChain(chain_id=f'c{i}',num_hops=1,fact_ids=[f'f{i}'],entity_path=[f'Q{i+1}',f'Q{i+101}'],start_entity_id=f'Q{i+1}',answer_entity_id=f'Q{i+101}',relation_path=['P150']) for i in range(10)]
    assert [c.chain_id for c in sample(cs)]==[c.chain_id for c in sample(list(reversed(cs)))]
    assert len(sample(cs,per_pattern=3))==3
    unsupported=cs[0].model_copy(update={'relation_path':['P99999']})
    assert classify(unsupported)[0]=='NEEDS_EXPERT_REVIEW'
