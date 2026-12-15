import json,collections
p='data/week5/work/source1_batch_stage_20261213_v2/working_candidate_facts.jsonl';r=[json.loads(x) for x in open(p,encoding='utf8')]
for k in ['source_id','label','domain','check_result','label_source']:print(k,collections.Counter(str(x.get(k)) for x in r).most_common(20))
print('quarantine',[(x['fact_id'],x.get('in_sample')) for x in r if (x.get('source_correction') or {}).get('candidate_inclusion')=='EXCLUDE_PENDING_REVIEW'])