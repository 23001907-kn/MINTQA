import pathlib,shutil,json
W=pathlib.Path('data/week5');P=W/'work/task2_batch_resolution_20261213';D=W/'delivery_current';S=P/'delivery_stage'
if S.exists():raise SystemExit('stage exists')
S.mkdir()
for n in ('candidate_facts_20_fields.jsonl','summary.py','popularity_results.jsonl'):shutil.copy2(D/n,S/n)
reviews=[json.loads(x) for x in (P/'sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()];changes=[json.loads(x) for x in (P/'condition_changes.jsonl').read_text(encoding='utf8').splitlines()];ids={x['fact_id'] for x in changes};by={x['fact_id']:x for x in reviews if x['source_id']=='1' and x['fact_id'] in ids}
f=S/'candidate_facts_20_fields.jsonl';facts=[json.loads(x) for x in f.read_text(encoding='utf8').splitlines()];seen=set()
for x in facts:
 if x['fact_id'] not in ids:continue
 r=by[x['fact_id']];seen.add(x['fact_id']);assert x['check_result']=='UNVERIFIED' and r['verdict']=='UNVERIFIED'
 x['fail_reason']={'1':{k:({'status':v['status'],'evidence':v.get('evidence'),'review_status':v.get('review_status')} ) for k,v in r['conditions'].items() if v['status']=='UNKNOWN'}}
assert seen==ids and len(facts)==12065 and all(len(x)==20 for x in facts)
f.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in facts),encoding='utf8')
s=S/'summary.py';t=s.read_text(encoding='utf8');old="'task2_closure_round2_20261213'/'sample_reviews_updated.jsonl'";new="'task2_batch_resolution_20261213'/'sample_reviews_updated.jsonl'";assert old in t;s.write_text(t.replace(old,new),encoding='utf8')
print('staged',len(seen),'facts')
