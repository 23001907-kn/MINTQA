import importlib.util,json,pathlib,math
P=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('sample_verifier',P/'verify_sample.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def rows(n):return [json.loads(x) for x in (P/n).read_text(encoding='utf8').splitlines() if x]
def test_fixed_sample_no_duplicate_attribution():
 a=rows('sample_verification_final.jsonl')
 assert len(a)==77 and len({(x['source_id'],x['fact_id']) for x in a})==77
def test_not_verdict_on_missing():
 for x in rows('unverified_remaining.jsonl'):
  assert x['verdict']=='UNVERIFIED' and x['missing_evidence']
def test_pass_conditions():
 for x in rows('sample_verification_final.jsonl'):
  if x['verdict']=='PASS':assert all(y['status'] in ('PASS','N/A') for y in x['conditions'].values())
def test_fail_must_have_evidence():
 for x in rows('sample_verification_final.jsonl'):
  if x['verdict']=='FAIL':assert x['fail_reason'] and any(y['status']=='FAIL' and y.get('evidence') for y in x['conditions'].values())
def test_wilson_one_of_one():
 a,b=m.wilson(1,1);assert abs(a-.206549314377)<1e-9 and b==1
def test_no_wilson_unresolved():
 z=json.loads((P/'source_sample_statistics.json').read_text(encoding='utf8'))
 assert all(x['wilson95'] is None and x['projected_valid'] is None for x in z if x['UNVERIFIED'])
def test_no_synthetic_revision():
 z=rows('wikidata_revision_evidence.jsonl'); assert all(x['revision'] and x['timestamp'] and x['cache_sha256'] for x in z)
def test_same_name_not_equivalent_by_normalization():
 assert m.stripname('xã A (cũ)')==m.stripname('xã A (mới)')
 a=next(x for x in rows('sample_verification_final.jsonl') if x['fact_id']=='1668-1-007-manual02a4-02'); assert a['conditions']['C4']['status']=='UNKNOWN'
def test_clause_extract_does_not_mix_next():
 assert 'hai' not in m.clause('1. một\n2. hai\n',1)
def test_property_absent_does_not_resolve_semantics():
 z=rows('wikidata_revision_evidence.jsonl');a=next(x for x in z if x['qid']=='Q128426003' and x['property']=='P585')
 assert a['absent_in_this_revision'] and a['semantic_equivalence']=='NOT_AUTOMATICALLY_ESTABLISHED'
