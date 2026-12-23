import pathlib,json,collections
r=[json.loads(x) for x in pathlib.Path('data/week5/work/task1_source25_hanoi_20261213/source5_68_role_matrix.jsonl').open(encoding='utf8')];print(collections.Counter(x['status'] for x in r))
for x in r:
 if x['province_type']!='merged_new':print(json.dumps(x,ensure_ascii=False))
