import json,collections,re
p='data/week5/work/source1_batch_stage_20261213_v2/working_candidate_facts.jsonl';a=[json.loads(x) for x in open(p,encoding='utf8')]
rows=[r for r in a if str(r.get('source_id'))=='1' and r.get('effective_date')=='2025-06-16']
print('total',len(rows));print('labels',collections.Counter(x.get('label') for x in rows));print('relations',collections.Counter(x.get('relation') for x in rows));print('id_formats',collections.Counter('match' if re.match(r'^(?:S1-)?(16\d\d)-(?:1-)?(\d{3})(?:-|$)',x['fact_id'],re.I) else 'other' for x in rows))
for x in rows[:3]:print(x['fact_id'],x['relation'],x.get('passed_date'))