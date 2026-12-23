import json,pathlib,collections
p=pathlib.Path('data/week5');w=p/'work/global_bulk_20261220';f=p/'delivery_current/candidate_facts_20_fields.jsonl'; data=json.loads((w/'mapping_preview.json').read_text(encoding='utf8'));es=data['records'];rows=[json.loads(x) for x in f.read_text(encoding='utf8').splitlines()];by={x['fact_id']:x for x in rows};assert len(es)==426 and len(rows)==len(by)==13489
for e in es:
 r=by[e['fact_id']]; old=r['object']; suffix='(trước sắp xếp; cần định danh)';assert old.endswith(suffix) and r['object_qid'] is None
 e['old_object']=old;e['new_object']=old[:-len(suffix)]+'(trước sắp xếp; định danh xuyên nguồn chưa hoàn tất)';r['object']=e['new_object']
assert all(len(x)==20 for x in rows)
(w/'contextual_fact_mapping.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in es),encoding='utf8');(w/'duplicate_review.json').write_text(json.dumps(data['duplicate_groups'],ensure_ascii=False,indent=2)+'\n',encoding='utf8');f.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8')
print('updated',len(es),'mentions in',len({x['resolution'] for x in es}),'resolutions')
