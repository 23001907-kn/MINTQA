import hashlib,importlib.util,json,pathlib,random
P=pathlib.Path('data/week5/final_three_tasks_20261211');R=pathlib.Path('data/week5/runs')
spec=importlib.util.spec_from_file_location('week5_3_base',P/'base_summary.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
def test_incomplete_sample_does_not_produce_wilson():
 rows=[{'fact_id':'1','source_ids':['1'],'label':'New','subject_qid':None,'object_qid':None,'effective_date':None,'checks_by_source':{'1':{'verdict':'PASS'}}},{'fact_id':'2','source_ids':['1'],'label':'New','subject_qid':None,'object_qid':None,'effective_date':None,'checks_by_source':{'1':{'verdict':'UNVERIFIED'}}}]
 raw={1:[{'fact':{'label':'New'}},{'fact':{'label':'New'}}]};x=base.compute(rows,raw)['rows'][0]
 assert x['PASS']==1 and x['UNVERIFIED']==1 and x['wilson95'] is None and x['pass_rate'] is None and x['projected_yield'] is None
def test_complete_sample_wilson_computable():
 rows=[{'fact_id':str(i),'source_ids':['1'],'label':'New','subject_qid':None,'object_qid':None,'effective_date':None,'checks_by_source':{'1':{'verdict':v}}} for i,v in enumerate(['PASS','FAIL'])]
 x=base.compute(rows,{1:[{'fact':{'label':'New'}},{'fact':{'label':'New'}}]})['rows'][0];assert x['wilson95'] is not None and x['pass_rate']==0.5
def test_fixed_samples_and_no_replacement():
 s=json.loads((P/'sample_audit.json').read_text(encoding='utf8'));assert len(s)==7 and all(x['algorithm_match'] and x['sample_duplicates']==0 and x['n']==min(30,x['N']) for x in s)
def test_historical_missing_and_zero_not_confused():
 rows=base.read(P/'popularity_results.jsonl');assert len(rows)==1000 and all(x['fact_pop_near_T1'] is None and x['F_R'] is None for x in rows);assert sum(x['fact_pop_2026']==0 for x in rows)==189
 assert hashlib.sha256((R/'prompt11a_20261209/sample.jsonl').read_bytes()).hexdigest()=='b655a3ad9c5284c4d8e5196476acf5be7f70ac3e1946613175fcc3d5ba3c1521'
def test_bot_creator_and_length_evidence():
 rows=base.read(P/'popularity_results.jsonl');new=json.loads((P/'bot_targeted_responses.json').read_text(encoding='utf8'))
 for v in new:
  if v['bot_stub']=='false':
   assert v['conservative_cleaned_length']>=3000 and all(x['bot_stub']=='false' for x in rows if x['subject_qid']==v['qid'])
 z=json.loads((P/'bot_creator_probe.json').read_text(encoding='utf8'));q=next(x for x in z if x['qid']=='Q20882297');rev=json.loads(q['records'][0]['response_text'])['query']['pages'][0]['revisions'][0];assert rev['parentid']==0 and rev['anon'] is True
def test_pdf_and_candidate_ids():
 x=json.loads((P/'pdf_comparison.json').read_text(encoding='utf8'));assert x['match'] and x['page_count']==4 and x['lines_checked']>=80
 a=base.read(P/'candidate_facts.jsonl');b=base.read(pathlib.Path('data/week5/final_review_20261211/candidate_facts.jsonl'));assert {x['fact_id'] for x in a}=={x['fact_id'] for x in b}
def test_not_double_count_cross_source():
 r=base.read(P/'candidate_facts.jsonl');assert len(r)==len({x['fact_id'] for x in r});assert sum(len(x['source_ids'])-1 for x in r)==2
def test_source6_validated_from_real_t1_and_vpf_evidence():
 p=json.loads(pathlib.Path('data/week5/recovery_20261211/wikidata_t1_responses.json').read_text(encoding='utf8'));z=next(x for x in p if x['qid']=='Q125704528');r=z['response']['query']['pages'][0]['revisions'][0];body=json.loads(r['slots']['main']['content'])
 assert r['revid']==2273583037 and r['timestamp']<='2024-12-31T16:59:59Z' and 'P1346' not in body['claims']
 a=next(x for x in base.read(P/'candidate_facts.jsonl') if x['fact_id']=='S6-B-VLEAGUE1-202425-CHAMPION')
 assert a['check_result']=='PASS' and a['effective_date']=='2025-06-15'
 v=next(x for x in base.read(P/'sample_reviews.jsonl') if x['fact_id']==a['fact_id']);assert v['verdict']=='PASS' and all(v['conditions'][k]['status']=='PASS' for k in ('C1','C2','C4','C5')) and v['conditions']['C3']['status']=='N/A'
 assert all(x['status']==200 for x in json.loads((P/'vpf_evidence_manifest.json').read_text(encoding='utf8')))
def test_source6_wilson_and_unverified_sources_na():
 s=json.loads((P/'sample_statistics.json').read_text(encoding='utf8'));a=next(x for x in s if x['source_id']=='6');assert a['PASS']==1 and a['UNVERIFIED']==0 and abs(a['wilson95'][0]-0.206549314377)<1e-9 and a['projected_valid_facts']==1
 assert all(x['wilson95'] is None and x['projected_valid_facts'] is None for x in s if x['UNVERIFIED'])