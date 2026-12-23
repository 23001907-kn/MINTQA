import json,pathlib
x=[json.loads(l) for l in pathlib.Path('data/week5/work/task1_bulk_source1_20261213/gazette_locator.jsonl').open(encoding='utf8')]
for r in x:
 if r['resolution']=='1667' and not(r['gazette_pages_full_quote'] and r['subject_literal_in_clause'] and r['object_name_literal_in_clause']):print(r['clause'],r['object'],r['gazette_pages_full_quote'],r['gazette_pages_prefix'])
