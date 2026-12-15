import json
p='data/week5/work/source1_batch_stage_20261213_v2/working_candidate_facts.jsonl'
for x in map(json.loads,open(p,encoding='utf8')):
 if x['fact_id']=='S1-1681-UPD-MUONGLAN-PARENT':print(json.dumps(x,ensure_ascii=False,indent=2))