import json,pathlib
rows=[json.loads(s) for s in pathlib.Path('data/week5/delivery_current/candidate_facts_20_fields.jsonl').open(encoding='utf8')]
for r in rows:
 if r['fact_id'] in ['S1-1654-050-origin-1','S1-1668-071-origin-3','S1-1663-014-parent','S1-1663-015-parent','S1-1663-017-parent']:print(r['fact_id'],r['subject'],r['object'],r['doc_url'])
