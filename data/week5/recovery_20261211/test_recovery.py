import hashlib,json,pathlib,re,subprocess,sys
P=pathlib.Path('data/week5/recovery_20261211');OLD=pathlib.Path('data/week5/final_delivery');R=pathlib.Path('data/week5/runs')
def rows(p):
 with p.open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def test_preserve_facts_and_changes():
 a=rows(OLD/'candidate_facts.jsonl');b=rows(P/'candidate_facts.jsonl');assert {x['fact_id'] for x in a}=={x['fact_id'] for x in b};changes=rows(P/'change_log.jsonl');assert len(changes)==52 and len({x['fact_id'] for x in changes})==52
 assert all(x['new']=='2025-06-12' for x in changes)
def test_sample_and_missing():
 assert sha(R/'prompt11a_20261209/sample.jsonl')=='b655a3ad9c5284c4d8e5196476acf5be7f70ac3e1946613175fcc3d5ba3c1521'
 a=rows(P/'popularity_results.jsonl');assert len(a)==1000 and all(x['fact_pop_near_T1'] is None for x in a);assert sum(x['property_id'] in ('P17','P27','P495') for x in a)==200
def test_bot_evidence_and_verdicts():
 evidence={x['qid']:x for x in json.loads((P/'bot_probe.json').read_text(encoding='utf8'))}
 for x in rows(P/'popularity_results.jsonl'):
  if x['bot_stub']=='false':assert evidence[x['subject_qid']]['conservative_cleaned_length']>=3000
  assert x['bot_stub']!='true'
 for x in rows(P/'candidate_facts.jsonl'):
  assert all(v.get('verdict')=='UNVERIFIED' for v in x['checks_by_source'].values())
def test_old_product_hashes():
 expected={'candidate_facts.jsonl':'e1d6b49714b5ed3f15d97e424697b07a6ba29e900fd7f6316862f6b50e71682e','popularity_results.jsonl':'196ab40655162140edbe5386af6f38232d5f5c3bd1b6ae0c2922de220721c07e','bao_cao_tuan5.pdf':'9c80f626a5be64f3d0c0d608a711f4e250b1dd593ac6ae9fb6a84af764da819a'}
 assert all(sha(OLD/n)==h for n,h in expected.items())