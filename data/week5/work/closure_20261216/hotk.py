import pathlib,json
f=[json.loads(x) for x in pathlib.Path('data/week5/delivery_current/candidate_facts_20_fields.jsonl').open(encoding='utf8')]
for r in f:
 if 'Hồ Thị Kỷ' in r['subject'] or 'Hồ Thị Kỷ' in str(r['object']):print(json.dumps(r,ensure_ascii=False))
