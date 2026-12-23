import json,pathlib,collections
w=pathlib.Path('data/week5/work/global_bulk_20261220');x=json.loads((w/'mapping_preview.json').read_text(encoding='utf8'));d=collections.defaultdict(list)
for r in x['records']:d[r['object_identity_key']].append((r['fact_id'],r['subject_internal_id']))
for k,v in d.items():
 if len(v)>1:print(k,v)
