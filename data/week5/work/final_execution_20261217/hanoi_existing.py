import json,pathlib
for r in map(json.loads,pathlib.Path('data/week5/delivery_current/candidate_facts_20_fields.jsonl').read_text(encoding='utf8').splitlines()):
 if 'Hà Nội' in r['subject'] and r['label']=='Updated':print(json.dumps(r,ensure_ascii=False))
