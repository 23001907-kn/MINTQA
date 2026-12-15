import json,collections
loc=[json.loads(s) for s in open('data/week5/work/task1_bulk_source1_20261213/gazette_locator.jsonl',encoding='utf8')];ev=[json.loads(s) for s in open('data/week5/work/task13_execution_20261214/evidence.jsonl',encoding='utf8')];covered={(x['clause'],x['canonical_object_label']) for x in []}
counts=collections.Counter(x['resolution'] for x in loc);print(counts.most_common(34));print('1656 clauses',collections.Counter(x['clause'] for x in loc if x['resolution']=='1656'))
