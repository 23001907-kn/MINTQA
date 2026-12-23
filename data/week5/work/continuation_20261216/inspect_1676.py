import json,pathlib,collections
x=[json.loads(l) for l in pathlib.Path('data/week5/work/task1_bulk_source1_20261213/gazette_locator.jsonl').open(encoding='utf8')];g=collections.defaultdict(list)
for r in x:
 if r['resolution']=='1676':g[r['clause']].append(r)
print('clauses',len(g),'signals',sum(map(len,g.values())))
for c,rs in g.items():print('\n',c,[(r['object'],r['scope_candidate']) for r in rs], '\n', ' '.join(rs[0]['clause_text'].split()))


