from datetime import datetime, timezone
import pytest
from src.collect_facts import parse_statement
from src.quality import check_facts, review_sample


def test_collector_retains_temporally_unknown_and_alias():
    labels=lambda text:{'vi':{'language':'vi','value':text}}
    entities={'Q1':{'labels':labels('A'),'aliases':{'vi':[{'language':'vi','value':'Tên A'}]}},
              'Q2':{'labels':labels('B')}, 'P131':{'labels':labels('địa điểm')}}
    statement={'id':'Q1$abc','rank':'normal','mainsnak':{'snaktype':'value','datatype':'wikibase-item','datavalue':{'value':{'id':'Q2'}}}}
    fact,reason=parse_statement('Q1','P131',statement,entities,'geography','2024-01-01T00:00:00Z')
    assert reason is None and fact.temporal_class=='TEMPORAL_CONTEXT_UNKNOWN'
    assert not fact.qa_eligible and fact.subject_aliases_vi==['Tên A']
    check_facts([fact])
    with pytest.raises(ValueError): check_facts([fact,fact])
    assert review_sample([fact])==[fact]


def test_qualified_temporal_statement():
    from src.temporal import classify_statement
    statement={'qualifiers':{'P580':[{'snaktype':'value','datatype':'time','datavalue':{'value':{'time':'+1900-01-01T00:00:00Z','precision':9,'calendarmodel':'Q1985727'}}}]}}
    assert classify_statement('P131',statement)=='TEMPORALLY_QUALIFIED'
    assert classify_statement('P131',{'qualifiers':{'P580':[]}})=='TEMPORAL_CONTEXT_UNKNOWN'
