import pytest
from src.schemas import KnowledgeFact,FactChain
from src.build_graph import FactGraph
from src.chain_validation import validate_path
from src.chain_temporal import assess
from src.generate_chains import generate,chain_id
from src.io_utils import read_jsonl,write_jsonl


def f(i,a,b,rel='P1',**kw):
    return KnowledgeFact(fact_id=f'f{i}',subject_id=a,subject_vi=a,relation_id=rel,relation_vi=rel,
        object_id=b,object_vi=b or 'literal',object_datatype='time' if b is None else 'wikibase-item',
        original_object_value={'time':'test'} if b is None else {'id':b},statement_id=f's{i}',**kw)


def test_lengths_literal_and_roundtrip(tmp_path):
    fs=[f(1,'Q1','Q2'),f(2,'Q2','Q3'),f(3,'Q3','Q4'),f(4,'Q4',None)]
    graph=FactGraph(fs); chains,stats,_=generate(graph,'fixture',100,100,100)
    selected=[c for c in chains if c.start_entity_id=='Q1']
    assert [c.num_hops for c in selected]==[1,2,3,4]
    assert selected[-1].answer_literal['datatype']=='time' and selected[-1].answer_entity_id is None
    assert all(not c.qa_eligible and c.evidence_statuses==['missing']*c.num_hops for c in chains)
    p=tmp_path/'chains.jsonl'; write_jsonl(p,chains); assert read_jsonl(p,FactChain)==chains
    assert selected[-1].chain_id==chain_id(fs)


def test_invalid_edges_and_shortcut():
    a=f(1,'Q1','Q2'); b=f(2,'Q2','Q3'); c=f(3,'Q3','Q1'); shortcut=f(4,'Q1','Q3','P9')
    assert validate_path([b,a])=='disconnected'
    assert validate_path([a,a])=='repeated_fact'
    assert validate_path([a,b,c])=='repeated_entity'
    assert validate_path([f(5,'Q1',None),b])=='literal_intermediate'
    graph=FactGraph([a,b,c,shortcut]); chains,_,flags=generate(graph,'x',100,100,100)
    target=next(x for x in chains if x.fact_ids==['f1','f2'])
    assert target.structural_shortcut and target.semantic_shortcut_status=='UNKNOWN'
    assert any(x['reason']=='repeated_entity' for x in flags)


def test_limits_and_conflict():
    fs=[f(i,'Q1','Q'+str(i+1),temporal_class='CONFLICTED' if i==1 else None) for i in range(1,6)]
    chains,stats,_=generate(FactGraph(fs),'x',100,100,2)
    assert len(chains)==2 and stats['rejected_counts']['pattern_limit']==3
    assert any(c.review_status=='CONFLICTED' and c.conflicting_fact_ids for c in chains)
    chains,stats,_=generate(FactGraph(fs),'x',100,1,100)
    assert stats['graph_expansions']==1 and stats['rejected_counts']['expansion_limit']>=1


def test_temporal_intersection_is_opt_in():
    def t(s): return {'time':'+'+s+'T00:00:00Z','precision':11,'calendarmodel':'http://www.wikidata.org/entity/Q1985727'}
    def q(a,b): return {'P580':[{'datavalue':{'value':t(a)}}], 'P582':[{'datavalue':{'value':t(b)}}]}
    a=f(1,'Q1','Q2',qualifiers=q('2000-01-01','2000-12-31'))
    b=f(2,'Q2','Q3',qualifiers=q('2001-01-01','2001-12-31'))
    c=f(3,'Q2','Q3',qualifiers=q('2000-05-01','2001-12-31'))
    assert assess([a,b])=='UNKNOWN'
    assert assess([a,b],require_simultaneous=True)=='INCOMPATIBLE'
    assert assess([a,c],require_simultaneous=True)=='COMPATIBLE'
    assert assess([a,f(4,'Q2','Q3')],require_simultaneous=True)=='UNKNOWN'
