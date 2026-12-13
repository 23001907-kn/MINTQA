import json,pathlib,collections,hashlib,re
P=pathlib.Path('data/week5/runs/prompt11a_20261209')
def rows(n):return [json.loads(x) for x in (P/n).read_text(encoding='utf8').splitlines() if x.strip()]
def test_sample_real_unique_and_structure():
 s=rows('sample.jsonl'); assert len(s)==1000
 assert len({(x['subject_qid'],x['property_id'],x['object_qid']) for x in s})==1000
 assert len({x['fact_id'] for x in s})==1000
 assert all(re.fullmatch(r'Q[1-9][0-9]*',x[k]) for x in s for k in ('subject_qid','object_qid'))
 assert all(x['provenance'] and x['provenance'][0]['statement_id'] for x in s)
def test_stratification():
 s=rows('sample.jsonl'); allowed=set('P17 P27 P495 P131 P36 P6 P488 P169 P286 P35 P39 P57 P50 P159 P19 P20'.split())
 assert all(x['property_id'] in allowed for x in s)
 assert sum(x['property_id'] in {'P17','P27','P495'} for x in s)<=200
def test_facts_refer_to_saved_claims():
 s=rows('sample.jsonl');cache={}
 for row in s:
  p=pathlib.Path(row['provenance'][0]['cache_file'])
  if p not in cache:cache[p]=json.loads(p.read_text(encoding='utf8'))['entities']
  claims=cache[p][row['subject_qid']]['claims'][row['property_id']]
  assert any(c['id']==row['provenance'][0]['statement_id'] and c['mainsnak']['datavalue']['value']['id']==row['object_qid'] for c in claims)
def test_no_fabricated_measurements_and_snapshot_separation():
 x=rows('fact_pop_status.jsonl'); assert len(x)==1000
 assert all(r['t1']['value'] is None and r['t1']['status']=='snapshot_unavailable' and r['t1']['snapshot_date'] is None for r in x)
 assert all(r['y2026']['value'] is None and r['y2026']['status']=='missing_data' and r['y2026']['snapshot_date']=='2026-11-01' for r in x)
def test_stats_and_replay():
 s=json.loads((P/'statistics.json').read_text(encoding='utf8')); assert s['sample_count']==sum(s['sample_by_property'].values())==1000 and s['restricted_count']==200
 for n in ['sample.jsonl','fact_pop_status.jsonl','statistics.json']:assert (P/n).read_bytes()==(P/'replay'/n).read_bytes()
 m=json.loads((P/'manifest.json').read_text(encoding='utf8'));assert hashlib.sha256((P/'sample.jsonl').read_bytes()).hexdigest()==m['sample_sha256']
 for path,h in m['input_sha256'].items():assert hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()==h
def test_uncertainties_are_not_hidden():
 s=rows('sample.jsonl'); x=json.loads((P/'statistics.json').read_text(encoding='utf8'))
 assert sum(not r['object_independently_checked'] for r in s)==x['identity_independently_unverified']==799
 assert all('qualifiers' in p for r in s for p in r['provenance'])
