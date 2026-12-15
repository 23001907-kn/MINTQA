import json,pathlib,subprocess,sys,collections
P=pathlib.Path('data/week5/final_delivery')
def readj(name):return [json.loads(x) for x in (P/name).read_text(encoding='utf8').splitlines()]
def test_candidates_required_unique_and_provenance():
 rows=readj('candidate_facts.jsonl');required=set('fact_id source_id domain relation label subject subject_qid object object_qid old_value effective_date passed_date doc_url intermediate_values quote access_date label_source in_sample check_result fail_reason'.split());assert len(rows)==len({r['fact_id'] for r in rows})
 assert all(required<=r.keys() and r['label'] in ('New','Updated','KG-new') and r['subject'] and r['relation'] and r['object'] for r in rows)
 assert sum(len(r['source_ids'])-1 for r in rows)==2
 assert all(r['check_result']!='not_checked' for r in rows if r['in_sample'])
 assert all(r['old_value'] is None for r in rows if r['label']=='New')

def test_verdicts_and_wilson_are_unresolved():
 s=json.loads((P/'source_summary.json').read_text(encoding='utf8'));assert sum(x['sampled'] for x in s)==77
 assert all(x['PASS']==0 and x['FAIL']==0 and x['UNVERIFIED']==x['sampled'] and x['wilson95'] is None and x['projected_yield'] is None for x in s)

def test_popularity_missing_and_evidence():
 rows=readj('popularity_results.jsonl');assert len(rows)==1000 and len({r['fact_id'] for r in rows})==1000
 assert sum(r['property_id'] in ('P17','P27','P495') for r in rows)<=200
 assert all(r['fact_pop_near_T1'] is None and r['F_R'] is None and r['bot_stub']=='unknown' for r in rows)
 assert all((r['vi_views_2024'] is None)==(not r['vi_views_12_months']) for r in rows)
 assert all(r['snapshot_2026']=='2026-11-01' and r['snapshot_near_T1'] is None for r in rows)
 assert all(r['sitelinks_T1'] is None or r['sitelinks_T1_provenance']['timestamp']<='2024-12-31T16:59:59Z' for r in rows)

def test_summary_reproducible_and_spearman_symmetric():
 r=subprocess.run([sys.executable,str(P/'build_delivery.py'),'--summarize'],capture_output=True,text=True,encoding='utf8',check=True)
 assert json.loads(r.stdout)==json.loads((P/'label_summary.json').read_text(encoding='utf8'))
 m=json.loads((P/'spearman_before.json').read_text(encoding='utf8'))
 for a in m['keys']:
  for b in m['keys']:
   assert m['n'][a][b]==m['n'][b][a]
   x,y=m['rho'][a][b],m['rho'][b][a];assert x is None and y is None or x is not None and y is not None and abs(x-y)<1e-12
 assert all(m['n']['fact_pop_near_T1'][k]==0 for k in m['keys'])