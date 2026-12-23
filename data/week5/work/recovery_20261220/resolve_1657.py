import json, pathlib
root=pathlib.Path('data/week5'); out=root/'work/recovery_20261220'; p=root/'delivery_current/candidate_facts_20_fields.jsonl'
rows=[json.loads(s) for s in p.read_text(encoding='utf8').splitlines()]
changes={'S1-1657-001-origin-1':('xã Thạch Lâm (trước sắp xếp; cần định danh)','xã Thạch Lâm (huyện Bảo Lâm, tỉnh Cao Bằng; trước sắp xếp)','VN-NEW-3000001'),'S1-1657-001-origin-1-split2-review':('xã Quảng Lâm (trước sắp xếp; cần định danh)','xã Quảng Lâm (huyện Bảo Lâm, tỉnh Cao Bằng; trước sắp xếp)','VN-NEW-3000002')}
byid={r['fact_id']:r for r in rows}; assert len(rows)==len(byid)==13489
source='https://hdndcaobang.gov.vn/uploads/ky-yeu-sach-dien-tu/1189-to-trinh-va-du-thao-nghi-quyet-ve-chu-truong-sap-nhap-don-vi-hanh-chinh-cap-xa_.pdf'
changes_record=[]
for fid,(before,after,iid) in changes.items():
 r=byid[fid]; assert r['object']==before and r['object_qid'] is None and r['check_result']=='UNVERIFIED';r['object']=after
 changes_record.append({'fact_id':fid,'old_object':before,'new_object':after,'object_internal_id':iid,'subject_internal_id':'VN-NEW-2000286','entity_type':'xã','district_before':'Bảo Lâm','province_before':'Cao Bằng','identity_status':'PRE_ARRANGEMENT_ENTITY_DISTINCT_FROM_NEW','evidence_url':source,'evidence_location':'trang 2 tài liệu; mục 4 Thành lập xã Quảng Lâm','evidence_text':'Xã Quảng Lâm và xã Thạch Lâm (huyện Bảo Lâm)','resolution':'1657/NQ-UBTVQH15 Điều 1 khoản 1','note':'Temporary internal ID; not a Wikidata QID. The 2025 Quảng Lâm is distinct from the same-named predecessor under the week-5 boundary rule; C1-C5 verdict remains UNVERIFIED.'})
assert all(len(r)==20 for r in rows)
(out/'nq1657_clause1_identity.json').write_text(json.dumps(changes_record,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
p.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf8')
print('updated candidate objects:',len(changes_record))
