import json,pathlib,collections,re,unicodedata
p=pathlib.Path('data/week5');w=p/'work/intensive_20261220';read=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()];ann=json.loads((w/'nso_annex_parsed.json').read_text(encoding='utf8'))['records'];entities=read(p/'work/sprint05_20261218/source1_new_subject_entities.jsonl');norm=lambda s:re.sub(r'\s+',' ',unicodedata.normalize('NFC',s or '').casefold()).strip().rstrip('.');pr=lambda s:re.sub(r'^(thành phố|tỉnh)\s+','',norm(s)); index=collections.defaultdict(list)
for r in ann:index[(norm(r['official_name']),pr(r['province']))].append(r)
matched=[];missing=[]
for e in entities:
 k=(norm(e['name']),pr(e['administrative_area_after'])); found=index[k]
 if len(found)==1:matched.append({'local_subject_id':e['internal_id'],'official_name':e['name'],'province':e['administrative_area_after'],'administrative_code_2025':found[0]['administrative_code'],'source_line':found[0]['line'],'resolution':e['resolution'],'clause':e['clause'],'candidate_ids':e['candidate_ids'],'status':'NAME_TYPE_PROVINCE_EXACT_NSO_DECISION19_2025','verified_qid':None})
 else:missing.append({'subject_id':e['internal_id'],'name':e['name'],'province':e['administrative_area_after'],'reason':'NOT_FOUND' if not found else 'AMBIGUOUS','matches':found})
(w/'subject_code_preview.json').write_text(json.dumps({'matched':matched,'missing':missing},ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps({'subjects':len(entities),'matches':len(matched),'missing':len(missing),'candidate_mentions':sum(len(x['candidate_ids']) for x in matched),'examples':missing[:12]},ensure_ascii=False))
