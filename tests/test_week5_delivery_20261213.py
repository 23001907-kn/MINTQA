import importlib.util,json,pathlib,subprocess,sys
P=pathlib.Path('data/week5/runs/week5_delivery_20261213')
spec=importlib.util.spec_from_file_location('week5_delivery_summary',P/'summary.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def test_delivery_integrity_and_corrected_source_clause():
    rows=m.read(P/'candidate_facts_20_fields.jsonl');ids={x['fact_id']:x for x in rows}
    assert len(ids)==len(rows)==11914
    assert 'S1-1679-003-parent' not in ids
    assert ids['S1-1687-059-origin-2']['object'].startswith('xã Tường Đa')
    assert all(set(x)==set(m.FIELDS) and x['in_sample'] is False for x in rows)

def test_summary_separates_historical_sample_and_unverified_counts():
    result=m.calculate();assert sum(x['n'] for x in result['historical_sample'].values())==77
    assert sum(x['pass'] for x in result['historical_sample'].values())==3
    assert all(x['official_sample'] is False and x['wilson95'] is None for x in result['historical_sample'].values())
    assert all(x['semantic_unique'] is None and x['verified_both_qid'] is None for x in result['rows'])
    assert result['popularity']['coverage']['fact_pop_near_T1']==0

def test_pdf_lines_match_current_calculation():
    r=subprocess.run([sys.executable,str(P/'summary.py'),'--check-pdf'],capture_output=True,text=True,encoding='utf8')
    assert r.returncode==0,r.stderr
    assert '"pages": 4' in r.stderr