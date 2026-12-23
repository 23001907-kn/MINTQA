import pathlib,json
x=[json.loads(s) for s in pathlib.Path('data/week5/work/closure_20261216/nq1655_clause_comparison.jsonl').open(encoding='utf8')]
for r in x:
 if r['clause'] in (13,38,62,63):print('\n',json.dumps(r,ensure_ascii=False,indent=2))
