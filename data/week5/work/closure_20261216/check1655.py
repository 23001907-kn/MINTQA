import json,pathlib,collections
rows=[json.loads(x) for x in pathlib.Path('data/week5/delivery_current/candidate_facts_20_fields.jsonl').open(encoding='utf8')];print([(r['fact_id'],r['subject'],r['object']) for r in rows if '1655' in r['fact_id']][:12])
