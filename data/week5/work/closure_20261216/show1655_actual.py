import json,pathlib
rows=[json.loads(s) for s in pathlib.Path('data/week5/delivery_current/candidate_facts_20_fields.jsonl').open(encoding='utf8')]
for cl in [13,38]:
 p=next(r for r in rows if r['fact_id']==f'S1-1655-{cl:03}-parent');print(cl,p['subject'],[(r['fact_id'],r['object']) for r in rows if r['subject']==p['subject'] and r['relation']=='hình thành từ'])
