import json,pathlib,re
root=pathlib.Path('data/week5'); out=root/'work/recovery_20261220'; p=root/'delivery_current/candidate_facts_20_fields.jsonl'
rows=[json.loads(s) for s in p.read_text(encoding='utf8').splitlines()]; previous=json.loads((out/'nq1657_clause1_identity.json').read_text(encoding='utf8'))
maprows={x['fact_id']:x for x in map(json.loads,(root/'work/sprint07_20261218/subject_fact_mapping.jsonl').read_text(encoding='utf8').splitlines())}
districts={2:['Bảo Lâm']*2,3:['Bảo Lâm']*2,4:['Bảo Lâm']*3,5:['Bảo Lâm']*3,6:['Bảo Lạc']*2,7:['Bảo Lạc']*3,8:['Bảo Lạc']*3,9:['Bảo Lâm','Bảo Lạc']}
counts={k:0 for k in districts}; evidence='https://hdndcaobang.gov.vn/uploads/ky-yeu-sach-dien-tu/1189-to-trinh-va-du-thao-nghi-quyet-ve-chu-truong-sap-nhap-don-vi-hanh-chinh-cap-xa_.pdf'; new=[]
for r in rows:
 m=re.fullmatch(r'S1-1657-(00[2-9])-origin-(\d+)',r['fact_id'])
 if not m: continue
 clause,index=map(int,m.groups()); district=districts[clause][index-1]; old=r['object']; name=re.sub(r' \(trước sắp xếp; cần định danh\)$','',old); name=re.sub(r' \(huyện (Bảo Lâm|Bảo Lạc)\)$','',name)
 assert name!=old and r['object_qid'] is None and r['check_result']=='UNVERIFIED'
 newname=f'{name} (huyện {district}, tỉnh Cao Bằng; trước sắp xếp)'; r['object']=newname
 new.append({'fact_id':r['fact_id'],'old_object':old,'new_object':newname,'object_internal_id':f'VN-NEW-300{len(previous)+len(new)+1:04d}','subject_internal_id':maprows[r['fact_id']]['subject_internal_id'],'entity_type':name.split(' ')[0] if name.startswith('xã ') else 'thị trấn','district_before':district,'province_before':'Cao Bằng','identity_status':'PRE_ARRANGEMENT_ENTITY','evidence_url':evidence,'evidence_location':f'mục {clause+3} phương án sắp xếp','resolution':f'1657/NQ-UBTVQH15 Điều 1 khoản {clause}','note':'Internal temporary ID; not a Wikidata QID. New and old same-named units have distinct IDs. Verdict unchanged.'});counts[clause]+=1
assert counts=={k:len(v) for k,v in districts.items()} and len(rows)==13489 and all(len(x)==20 for x in rows)
(out/'nq1657_identity_evidence.json').write_text(json.dumps(previous+new,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
p.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8')
print('resolved',len(previous)+len(new),'old-unit mentions in 9 clauses')
