import json,pathlib
p=pathlib.Path('data/week5/delivery_current/candidate_facts_20_fields.jsonl');R=[json.loads(s) for s in p.read_text(encoding='utf8').splitlines()]
for r in R:
 if r['source_id'] in ('2','2|5','5|2') and 'hà nội' in str(r['subject']).casefold():print(r['fact_id'],r['relation'],r['object'])
