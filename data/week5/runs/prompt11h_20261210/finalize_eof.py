import json,pathlib,datetime,collections
import scripts.week5_popularity_11e as e
p=pathlib.Path('data/week5/runs/prompt11h_20261210'); old=pathlib.Path('data/week5/runs/prompt11g_20261210/checkpoint.json')
a=json.loads((p/'baseline_checkpoint.json').read_text(encoding='utf8')); b=json.loads((p/'checkpoint.json').read_text(encoding='utf8')); rows=[json.loads(x) for x in e.S.read_text(encoding='utf8').splitlines()]; source=json.loads((p/'fact_results.json').read_text(encoding='utf8'))
annotations={v['fact_id']:v for v in map(json.loads,pathlib.Path('data/week5/runs/prompt11e_20261210/result_annotations.jsonl').read_text(encoding='utf8').splitlines())}
assert e.sha(old)==e.sha(p/'baseline_checkpoint.json')=='b96b9e3a6c446ca01710d00b469c6ed3a98f39d6e88f6fcbb806479aaef13b00'
assert e.hashes()==a['hashes']==b['hashes'];assert b['eof'] and b['complete_valid'] and not b['parser_errors'] and not b['reference_disagreements']; assert len(rows)==len(source)==len(annotations)==1000
assert b['pages_total']>a['pages_total'] and b['pages_eligible']>a['pages_eligible'] and b['sentences']>=a['sentences']
for name in b['policies']:
 assert len(a['counts'][name])==len(b['counts'][name])==1000 and all(x<=y for x,y in zip(a['counts'][name],b['counts'][name]))
 assert all(b['evidence'][name].get(k)==v for k,v in a['evidence'][name].items())
 assert all((v>0)==(rows[i]['fact_id'] in b['evidence'][name]) for i,v in enumerate(b['counts'][name]))
reviews={z['fact_id']:z for z in map(json.loads,(p/'evidence_review.jsonl').read_text(encoding='utf8').splitlines())}
results=[]
for i,(r,sc) in enumerate(zip(rows,source)):
 assert r['fact_id']==sc['fact_id']; an=annotations[r['fact_id']]; res={}
 for mode in b['policies']:
  count=b['counts'][mode][i]; eligible=not an['missing_alias'] and (mode!='strict_experimental' or not an['strict_no_unique_alias']); reason=None if eligible else ('missing_alias' if an['missing_alias'] else 'strict_no_unique_alias')
  assert sc['results'][mode]['partial_count']==count
  res[mode]={'fact_pop_dump2026_alias_current':count if eligible else None,'fact_pop_2026':count if eligible else None,'status':('computed' if count else 'zero_verified') if eligible else 'NA','na_reason':reason,'evidence':b['evidence'][mode].get(r['fact_id'])}
 results.append({'fact_id':r['fact_id'],'subject_qid':r['subject_qid'],'object_qid':r['object_qid'],'relation':r.get('property_id'),'sample_provenance':r.get('provenance'),'object_independently_checked':r.get('object_independently_checked'),'alias_ambiguous_in_sample':an['has_ambiguous_alias'],'context_ambiguous':an['context_ambiguous'],'strict_no_unique_alias':an['strict_no_unique_alias'],'evidence_review':reviews.get(r['fact_id']),'results':res})
e.atomic(p/'fact_pop_dump2026_alias_current.json',results)
summary={mode:dict(collections.Counter(r['results'][mode]['status'] for r in results)) for mode in b['policies']}
report={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_checkpoint_sha256':e.sha(old),'checkpoint_sha256':e.sha(p/'checkpoint.json'),'fact_results_sha256':e.sha(p/'fact_pop_dump2026_alias_current.json'),'hashes':b['hashes'],'pages_total':b['pages_total'],'pages_eligible':b['pages_eligible'],'sentences':b['sentences'],'eof':b['eof'],'complete_valid':b['complete_valid'],'parser_errors':b['parser_errors'],'reference_disagreements':b['reference_disagreements'],'reference_checked_sentences':b['reference_checked_sentences'],'wall_seconds_since_11g':b['wall_seconds']-a['wall_seconds'],'pages_since_11g':b['pages_eligible']-a['pages_eligible'],'peak_rss_bytes':b['peak_rss_bytes'],'matched':{k:sum(x>0 for x in v) for k,v in b['counts'].items()},'status_counts':summary,'missing_alias':sum(x['missing_alias'] for x in annotations.values()),'strict_no_unique_alias':sum(x['strict_no_unique_alias'] for x in annotations.values()),'ambiguous_alias':sum(x['has_ambiguous_alias'] for x in annotations.values()),'context_ambiguous':sum(x['context_ambiguous'] for x in annotations.values()),'old_11g_checkpoint_unchanged':True,'old_evidence_unchanged':True,'alias_metadata_limit':'Object alias requested 2026-12-09; old subject cache retrieval time unknown. Historical validity at 2026-11-01 not established.','metric_caveat':'Lexical co-occurrence, not proof of identity or semantic relation; alias ambiguity retained as flag.','runtime_failure':False,'parser_failure':False,'intentional_stop':False}
e.atomic(p/'qa_report.json',report); print(json.dumps(report,ensure_ascii=False,indent=2))