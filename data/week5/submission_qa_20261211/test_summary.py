import copy,importlib.util,json,pathlib,subprocess,sys
P=pathlib.Path('data/week5/submission_qa_20261211');spec=importlib.util.spec_from_file_location('submission_summary',P/'summary.py');s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
def row(fid,source):
 return {'fact_id':fid,'source_ids':source,'label':'New','subject_qid':'Q1','object_qid':'Q2','effective_date':None,'checks_by_source':{k:{'verdict':'UNVERIFIED'} for k in source}}
def test_cross_source_not_double_counted():
 facts=[row('a',['2','5']),row('b',['2'])];raw={2:[{'fact':{'label':'New'}},{'fact':{'label':'New'}}],5:[{'fact':{'label':'New'}}]}
 z=s.compute(facts,raw);assert z['total_unique_fact_ids']==2 and z['source_attributions']==3 and z['cross_source_same_id']==1
 assert [x['unique_source_fact_ids'] for x in z['rows']]==[2,1]
def test_unverified_is_not_failure_and_wilson_na():
 z=s.compute([row('a',['2'])],{2:[{'fact':{'label':'New'}}]})['rows'][0];assert z['UNVERIFIED']==1 and z['FAIL']==0 and z['wilson95'] is None and z['projected_yield'] is None
def test_wilson_computation():
 z=s.wilson(5,10);assert abs(z[0]-0.23659)<0.0001 and abs(z[1]-0.76341)<0.0001
def test_real_candidate_ids_and_pdf_agree():
 a=s.read(P/'candidate_facts.jsonl');b=s.read(P.parent/'recovery_20261211/candidate_facts.jsonl');assert {x['fact_id'] for x in a}=={x['fact_id'] for x in b}
 raw={i:s.read(p) for i,p in s.U.items()};z=s.compute(a,raw);result=s.pdf_check(P/'bao_cao_tuan5.pdf',z);assert result['match'] and result['rows_matched']==len(z['rows'])
def test_date_and_qid_syntax():
 x=row('a',['2']);x['subject_qid']='S1';x['effective_date']='2025-02-30';r=s.compute([x],{2:[{'fact':{'label':'New'}}]})['rows'][0];assert r['qid_both']==0 and r['effective_exact_day']==0
def test_new_bot_false_requires_t1_prose():
 from src.week5_popularity_11c import clean
 records=json.loads((P/'bot_targeted_responses.json').read_text(encoding='utf8'))
 q=next(x for x in records if x['qid']=='Q130748709');revision=json.loads(q['response_text'])['query']['pages'][0]['revisions'][0]
 assert revision['timestamp'] <= '2024-12-31T16:59:59Z'
 prose,_=clean(revision['slots']['main']['content']);assert len(prose)==6032 and len(prose)>1500
 rows=[x for x in s.read(P/'popularity_results.jsonl') if x['subject_qid']==q['qid']];assert rows and all(x['bot_stub']=='false' for x in rows)
