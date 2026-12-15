import json,collections
p='data/week5/delivery_current/candidate_facts_20_fields.jsonl'
a=[json.loads(s) for s in open(p,encoding='utf8') if s.strip()];
for r in [x for x in a if x['fact_id'].startswith('S1-1656-017')]:print(json.dumps(r,ensure_ascii=False))
print('REL',collections.Counter(x['relation'] for x in a if str(x['source_id'])=='1'))
