import collections,datetime,json,pathlib
import scripts.week5_popularity_11e as e
p=pathlib.Path('data/week5/runs/prompt11h_20261210')
a=json.loads((p/'baseline_checkpoint.json').read_text(encoding='utf8'))
b=json.loads((p/'checkpoint.json').read_text(encoding='utf8'))
old=pathlib.Path('data/week5/runs/prompt11g_20261210/checkpoint.json')
assert e.sha(old)==e.sha(p/'baseline_checkpoint.json')=='b96b9e3a6c446ca01710d00b469c6ed3a98f39d6e88f6fcbb806479aaef13b00'
assert e.hashes()==a['hashes']==b['hashes']
assert b['pages_total']>a['pages_total'] and b['pages_eligible']>a['pages_eligible'] and b['sentences']>=a['sentences']
assert b['parser_errors']==a['parser_errors']==[] and b['reference_disagreements']==0
for name in a['policies']:
 assert len(a['counts'][name])==len(b['counts'][name])==1000
 assert all(x<=y for x,y in zip(a['counts'][name],b['counts'][name]))
 assert all(b['evidence'][name].get(k)==v for k,v in a['evidence'][name].items())
assert not b['eof']
rows=[json.loads(x) for x in e.S.read_text(encoding='utf8').splitlines()]
annotations={v['fact_id']:v for v in map(json.loads,pathlib.Path('data/week5/runs/prompt11e_20261210/result_annotations.jsonl').read_text(encoding='utf8').splitlines())}
results=[]
for i,r in enumerate(rows):
 z=annotations[r['fact_id']]
 results.append({'fact_id':r['fact_id'],'subject_qid':r['subject_qid'],'object_qid':r['object_qid'],'missing_alias':z['missing_alias'],'strict_no_unique_alias':z['strict_no_unique_alias'],'context_ambiguous':z['context_ambiguous'],'results':{name:{'partial_count':b['counts'][name][i],'fact_pop_2026':None,'status':'missing_alias' if z['missing_alias'] else 'scan_incomplete','evidence':b['evidence'][name].get(r['fact_id'])} for name in b['policies']}})
e.atomic(p/'fact_results_partial.json',results)
report={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_checkpoint_sha256':e.sha(old),'checkpoint_sha256':e.sha(p/'checkpoint.json'),'hashes':b['hashes'],'policies':b['policies'],'pages_total':b['pages_total'],'pages_eligible':b['pages_eligible'],'sentences':b['sentences'],'eof':b['eof'],'parser_errors':b['parser_errors'],'reference_disagreements':b['reference_disagreements'],'reference_checked_sentences':b['reference_checked_sentences'],'wall_seconds_cumulative':b['wall_seconds'],'wall_seconds_since_11g':b['wall_seconds']-a['wall_seconds'],'pages_since_11g':b['pages_eligible']-a['pages_eligible'],'peak_rss_bytes':b['peak_rss_bytes'],'partial_match_facts':{k:sum(x>0 for x in v) for k,v in b['counts'].items()},'missing_alias':sum(z['missing_alias'] for z in annotations.values()),'strict_no_unique_alias':sum(z['strict_no_unique_alias'] for z in annotations.values()),'official_fact_pop_count':0,'zero_verified_count':0,'na_count_per_policy':1000,'old_11g_checkpoint_unchanged':True,'old_evidence_unchanged':True,'metadata_limitation':'Object alias requests 2026-12-09T16:49:13Z to 16:49:40Z; old subject cache retrieval time unknown. Alias validity at 2026-11-01 is not established.','provenance_annotations_sha256':e.sha(pathlib.Path('data/week5/runs/prompt11e_20261210/result_annotations.jsonl')),'metric_description':'lexical co-occurrence, not semantic relation verification; fact_pop_dump2026_alias_current'}
e.atomic(p/'qa_report.json',report)
print(json.dumps(report,ensure_ascii=False,indent=2))