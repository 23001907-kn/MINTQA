from src.temporal_intervals import interval_compatibility
from src.balanced import stratified
from src.schemas import KnowledgeFact


def t(x): return {'time':'+'+x+'T00:00:00Z','precision':11,'calendarmodel':'http://www.wikidata.org/entity/Q1985727'}


def test_temporal_three_valued():
    assert interval_compatibility((t('2000-01-01'),t('2001-01-01')),(t('2001-01-01'),t('2002-01-01'))) == 'COMPATIBLE'
    assert interval_compatibility((t('2000-01-01'),t('2000-12-31')),(t('2001-01-01'),t('2002-01-01'))) == 'INCOMPATIBLE'
    assert interval_compatibility((t('2000-01-01'),None),(t('2001-01-01'),t('2002-01-01'))) == 'UNKNOWN'
    x=t('2000-01-01'); x['precision']=9
    assert interval_compatibility((x,t('2000-12-31')),(t('2001-01-01'),t('2002-01-01'))) == 'UNKNOWN'


def test_sampling_shortfall_and_stability():
    facts=[KnowledgeFact(fact_id=str(i),subject_id='Q'+str(i),subject_vi='a',relation_id='P1',relation_vi='r',object_vi='b',domain=d) for i,d in enumerate(['literature','history','geography','geography'],1)]
    one=stratified(facts,target=2); two=stratified(list(reversed(facts)),target=2)
    assert [f.fact_id for f in one]==[f.fact_id for f in two]
    assert len(one)==4
from src.evidence import parse_wikipedia_pages,find_ambiguous_mention
import pytest


def test_revision_and_mention_are_not_verification():
    data={'query':{'pages':[{'title':'A','pageid':12,'fullurl':'https://vi.wikipedia.org/wiki/A','revisions':[{'revid':3,'timestamp':'2024-01-01T00:00:00Z','slots':{'main':{'content':'Line 1\nNguyễn Du có tên trong bài.'}}}]}]}}
    page=parse_wikipedia_pages(data)['A']
    assert page['revision_id']==3
    found=find_ambiguous_mention(page['content'],'Nguyễn Du')
    assert found['status']=='EVIDENCE_AMBIGUOUS' and 'line 2' in found['location']
    assert find_ambiguous_mention(page['content'],'Hà Nội')['status']=='EVIDENCE_NOT_FOUND'
    with pytest.raises(ValueError): parse_wikipedia_pages({})
