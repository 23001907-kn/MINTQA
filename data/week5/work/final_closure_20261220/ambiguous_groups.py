import json,pathlib,collections
p=pathlib.Path('data/week5');w=p/'work/final_closure_20261220';rd=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()]; refs=rd(p/'work/intensive_20261220/crosswalk_matched_reference.jsonl');g=collections.defaultdict(list)
for x in refs:g[(x['province_reference'].casefold(),x['old_name'].casefold())].append(x)
out=[]
for (province,name),items in sorted(g.items()):
 codes=sorted({x['old_code_reference'] for x in items if x['old_code_reference']});districts=sorted({x['district_reference'] for x in items if x['district_reference']})
 if len(codes)>1:out.append({'province':province,'old_name':name,'reference_codes':codes,'reference_districts':districts,'fact_ids':[x['fact_id'] for x in items],'status':'AMBIGUOUS_HOMONYM_REFERENCE_NOT_OFFICIAL_PROOF'})
(w/'ambiguous_homonyms_reference.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8');preview=json.loads((p/'work/intensive_20261220/subject_code_preview.json').read_text(encoding='utf8'));print('preview keys',preview.keys());print('homonym groups',len(out),'fact mentions',sum(len(x['fact_ids']) for x in out));print(json.dumps(out[:3],ensure_ascii=False))
