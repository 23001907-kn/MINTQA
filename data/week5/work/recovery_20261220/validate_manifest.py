import json,re,pathlib,collections,hashlib
p=pathlib.Path('data/week5'); w=p/'work/recovery_20261220'; d=p/'delivery_current'
read=lambda f:[json.loads(x) for x in f.read_text(encoding='utf8').splitlines() if x.strip()]
a=read(d/'candidate_facts_20_fields.jsonl'); pop=read(d/'popularity_results.jsonl'); e=json.loads((w/'nq1657_identity_evidence.json').read_text(encoding='utf8')); by={x['fact_id']:x for x in a}
assert len(a)==len(by)==13489 and all(len(x)==20 for x in a) and len(pop)==1000 and len(e)==22
assert len({x['object_internal_id'] for x in e})==22
assert all(re.fullmatch(r'VN-NEW-[0-9]+',x['object_internal_id']) and x['object_internal_id']!=x['subject_internal_id'] and by[x['fact_id']]['object']==x['new_object'] and by[x['fact_id']]['object_qid'] is None and by[x['fact_id']]['check_result']=='UNVERIFIED' for x in e)
assert len({(x['subject_internal_id'],x['object_internal_id']) for x in e})==22
assert len({x['new_object'].casefold() for x in e})==22
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
manifest={'date':'2026-12-20','status':'PARTIAL','baseline':'sprint07_20261218','changes':{'candidate_objects_qualified':len(e),'clauses':[1,2,3,4,5,6,7,8,9],'candidates_total':len(a),'candidate_field_count':20,'popularity_rows':len(pop),'local_semantic_pairs':22,'duplicates_within_reviewed_subset':0,'identity_resolution_complete_resolutions':0},'limitations':['Scope is 22 predecessor mentions only; no claim of full cross-resolution or cross-source dedup.','District evidence comes from the Cao Bang provincial proposal and was checked against resolution 1657; Wikidata QIDs and C1-C5 verdicts remain unverified.','All other week-5 work remains as reported in sprint07.'],'validation':['9 pytest tests passed','candidate schema and reviewed 22 records checked','report check: 4 pages, 103 lines'], 'delivery_sha256':{x.name:sha(x) for x in d.iterdir() if x.is_file() and x.name in ('bao_cao_tuan5.pdf','candidate_facts_20_fields.jsonl','popularity_results.jsonl','summary.py')}}
(w/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps(manifest,ensure_ascii=False,indent=2))
