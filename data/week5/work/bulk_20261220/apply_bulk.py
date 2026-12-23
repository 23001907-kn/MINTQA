import json,pathlib,collections,re
p=pathlib.Path('data/week5');w=p/'work/bulk_20261220';d=p/'delivery_current'; f=d/'candidate_facts_20_fields.jsonl'
rows=[json.loads(x) for x in f.read_text(encoding='utf8').splitlines()]; by={x['fact_id']:x for x in rows}; preview=json.loads((w/'bulk_preview.json').read_text(encoding='utf8')); found=preview['found']; prior=json.loads((p/'work/recovery_20261220/nq1657_identity_evidence.json').read_text(encoding='utf8'))
assert len(found)==104 and len(rows)==len(by)==13489 and len({x['fact_id'] for x in found})==104
assert not ({x['fact_id'] for x in found}&{x['fact_id'] for x in prior})
assert len({x['object_internal_id'] for x in found+prior})==126
assert len({(x['subject_internal_id'],x['new_object'].casefold()) for x in found+prior})==126
for x in found:
 r=by[x['fact_id']]; assert r['object']==x['old_object'] and r['object_qid'] is None and r['check_result']=='UNVERIFIED'; r['object']=x['new_object']
assert all(len(x)==20 for x in rows)
(w/'resolved_identity.json').write_text(json.dumps(found,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
f.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8')
print('updated',len(found),'candidates; reviewed total',len(found)+len(prior))
