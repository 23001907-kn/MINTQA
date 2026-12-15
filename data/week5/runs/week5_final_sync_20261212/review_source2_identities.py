import pathlib,json,re,hashlib,os,collections
P=pathlib.Path('data/week5/runs/week5_final_sync_20261212');B=pathlib.Path('data/week5/runs/evidence_resolution_20261212');O=pathlib.Path('data/week5/runs/week5_completion_20261212')
def load(p):
 with p.open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def save(p,rows):
 tmp=p.with_suffix('.tmp')
 with tmp.open('w',encoding='utf8',newline='\n') as f:
  for x in rows:f.write(json.dumps(x,ensure_ascii=False)+'\n')
  f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)
# Each row below was read against the signed PDF, Article 1, clauses 1–23.
manual={
'S2-01-part-1':('Tuyên Quang','Hà Giang',1,1),'S2-01-part-2':('Tuyên Quang','Tuyên Quang',1,1),
'S2-03-part-1':('Thái Nguyên','Bắc Kạn',3,1),'S2-03-part-2':('Thái Nguyên','Thái Nguyên',3,1),
'S2-04-part-2':('Phú Thọ','Hòa Bình',4,1),'S2-05-part-1':('Bắc Ninh','Bắc Giang',5,2),'S2-05-part-2':('Bắc Ninh','Bắc Ninh',5,2),
'S2-06-part-1':('Hưng Yên','Thái Bình',6,2),'S2-07-part-2':('Hải Phòng','Hải Dương',7,2),
'S2-08-part-1':('Ninh Bình','Hà Nam',8,2),'S2-08-part-2':('Ninh Bình','Nam Định',8,2),
'S2-09-part-2':('Quảng Trị','Quảng Trị',9,2),'S2-10-part-1':('Đà Nẵng','Đà Nẵng',10,2),'S2-10-part-2':('Đà Nẵng','Quảng Nam',10,2),
'S2-11-part-1':('Quảng Ngãi','Kon Tum',11,2),'S2-13-part-2':('Khánh Hòa','Khánh Hòa',13,3),
'S2-14-part-2':('Lâm Đồng','Bình Thuận',14,3),'S2-14-part-3':('Lâm Đồng','Lâm Đồng',14,3),
'S2-15-part-1':('Đắk Lắk','Phú Yên',15,3),'S2-16-part-1':('Hồ Chí Minh','Hồ Chí Minh',16,3),
'S2-16-part-3':('Hồ Chí Minh','Bình Dương',16,3),'S2-18-part-2':('Tây Ninh','Tây Ninh',18,3),
'S2-19-part-1':('Cần Thơ','Cần Thơ',19,4),'S2-19-part-3':('Cần Thơ','Hậu Giang',19,4),
'S2-20-part-2':('Vĩnh Long','Trà Vinh',20,4),'S2-20-part-3':('Vĩnh Long','Vĩnh Long',20,4),
'S2-21-part-1':('Đồng Tháp','Tiền Giang',21,4),'S2-22-part-2':('Cà Mau','Cà Mau',22,4),'S2-23-part-2':('An Giang','An Giang',23,4)}
rows=load(B/'sample_reviews_updated.jsonl'); selected=[x for x in rows if x['source_id']=='2' and x['label']=='New']
assert len(manual)==len(selected)==29 and set(manual)=={r['fact_id'] for r in selected}
olds={name:i+1 for i,name in enumerate(sorted({x[1] for x in manual.values()}))}
registry=json.loads((B/'temporary_entity_registry.json').read_text(encoding='utf8'))
url='https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/6/202qh.signed.pdf';pdf=O/'qd_202_2025.pdf'
changes=[]
for r in selected:
 subj,obj,clause,page=manual[r['fact_id']]
 assert subj.casefold() in r['subject'].casefold() and obj.casefold() in r['object'].casefold()
 assert r['conditions']['C4']['status']=='UNKNOWN'
 sid=f'VN-NEW-{991000+clause:06d}';oid=f'VN-NEW-{992000+olds[obj]:06d}'
 evidence={'source_pdf':str(pdf),'source_url':url,'pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'page':page,'article':1,'clause':clause,'subject_temp_id':sid,'object_temp_id':oid,'subject_name':r['subject'],'object_name':r['object'],'identity_basis':'Nghị quyết quy định tỉnh/thành phố mới và các đơn vị cũ hợp nhất; cùng tên nhưng ranh giới mới khác, giữ mã tách biệt.','verifier':'Codex, đọc đối chiếu trực tiếp PDF ký số và từng bộ ba','is_wikidata_qid':False}
 r['conditions']['C4']={'status':'PASS','evidence':evidence}
 r['missing_evidence']=[x for x in r.get('missing_evidence',[]) if x['condition']!='C4']
 r['verification_method']='Đọc trực tiếp khoản nghị quyết ký số và đối chiếu riêng subject/object; các điều kiện khác giữ nguyên.'
 changes.append({'fact_id':r['fact_id'],'source_id':'2','condition':'C4','old':'UNKNOWN','new':'PASS','evidence':evidence})
for clause in sorted({v[2] for v in manual.values()}):
 subj=next(v[0] for v in manual.values() if v[2]==clause);registry.append({'id':f'VN-NEW-{991000+clause:06d}','name':subj,'identity_period':'thực thể cấp tỉnh mới 2025','article':1,'clause':clause,'source_url':url,'is_wikidata_qid':False})
for obj,i in olds.items():registry.append({'id':f'VN-NEW-{992000+i:06d}','name':obj,'identity_period':'đơn vị cấp tỉnh trước sắp xếp 2025','source_url':url,'is_wikidata_qid':False})
assert len({x['id'] for x in registry})==len(registry)
save(P/'sample_reviews_updated.jsonl',rows);save(P/'new_condition_changes.jsonl',changes)
(P/'temporary_entity_registry.json').write_text(json.dumps(registry,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'individually_checked':len(changes),'prior_entities':7,'new_entities':len(registry)-7,'verdicts':dict(collections.Counter(r['verdict'] for r in rows)),'unknown':dict(collections.Counter(k for r in rows for k,v in r['conditions'].items() if v['status']=='UNKNOWN'))},ensure_ascii=False))
