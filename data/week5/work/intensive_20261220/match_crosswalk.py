import json,pathlib,collections,unicodedata,re
p=pathlib.Path('data/week5');w=p/'work/intensive_20261220';read=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()];x=read(w/'crosswalk_reference.jsonl');f=read(p/'delivery_current/candidate_facts_20_fields.jsonl');identity={r['fact_id']:r for r in read(w/'fact_identity_new.jsonl')}; old={r['fact_id']:r for r in read(p/'work/batch1000_20261220/fact_mapping.jsonl')};norm=lambda s:re.sub(r'\s+',' ',unicodedata.normalize('NFC',s or '').casefold()).strip().rstrip('.'); index=collections.defaultdict(list)
for r in x:
 if r['ma_xa_cu'] and r['quan_huyen_cu'] and r['tinh_cu'] and r['ma_xa_moi']:index[(r['ma_xa_moi'],norm(r['ten_xa_cu']))].append(r)
out=[];errors=collections.Counter()
for fct in f:
 if fct['source_id']!='1' or fct['relation']!='hình thành từ' or fct['fact_id'] in old:continue
 s=identity.get(fct['fact_id'])
 if not s:errors['subject_not_nso_exact']+=1;continue
 oldname=re.sub(r'\s*\(.*$','',fct['object']); found=index[(s['subject_administrative_code'],norm(oldname))]
 groups={(r['ma_xa_cu'],norm(r['quan_huyen_cu']),norm(r['tinh_cu'])) for r in found}
 if len(groups)!=1:errors['not_found' if not groups else 'ambiguous']+=1;continue
 r=found[0];out.append({'fact_id':fct['fact_id'],'subject_global_id':s['subject_global_id'],'new_code_2025':s['subject_administrative_code'],'old_name':oldname,'old_code_reference':r['ma_xa_cu'],'district_reference':r['quan_huyen_cu'],'province_reference':r['tinh_cu'],'scope_reference':r['pham_vi'],'source_line':r['source_line'],'reference_url':'https://github.com/HuyChuong/vietnam-administrative-units/blob/main/data/xa-cu-moi.csv','status':'REFERENCE_MATCH_NOT_OFFICIAL_PROOF','legal_doc_url':fct['doc_url']})
(w/'crosswalk_matched_reference.jsonl').write_text(''.join(json.dumps(z,ensure_ascii=False)+'\n' for z in out),encoding='utf8');print(json.dumps({'matches':len(out),'unique_old_codes':len({z['old_code_reference'] for z in out}),'errors':dict(errors)},ensure_ascii=False))
