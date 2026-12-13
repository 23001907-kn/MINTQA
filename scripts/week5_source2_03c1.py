import json, hashlib
from pathlib import Path
R=Path.cwd(); B=R/'data/week5'; O=B/'runs/prompt03c1_20261208'
if (O/'manifest.json').exists(): raise FileExistsError('Run already exists; do not overwrite')
def load(p): return [json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x]
inv=B/'runs/prompt03a_20261208/province_inventory.jsonl'; ids=B/'runs/prompt03b_20261208/identity_final.jsonl'
units=load(inv); roles=load(ids); assert len(units)==34 and len(roles)==75
areas=['Tuyên Quang','Yên Bái','Thái Nguyên','Phú Thọ','Bắc Giang','Hưng Yên','Hải Phòng','Ninh Bình','Quảng Bình','Đà Nẵng','Quảng Ngãi','Bình Định','Khánh Hòa','Lâm Đồng','Đắk Lắk','Thành phố Hồ Chí Minh','Đồng Nai','Long An','Cần Thơ','Vĩnh Long','Tiền Giang','Cà Mau','Kiên Giang']
url='https://xaydungchinhsach.chinhphu.vn/du-kien-ten-goi-cac-don-vi-hanh-chinh-cap-tinh-moi-sau-sap-nhap-hop-nhat-119250414065709871.htm'
t1={'tỉnh Quảng Trị':('thành phố Đông Hà','https://dongha.quangtri.gov.vn/documents/39955/0/1.%2BBAOCAO%2BTOM%2BTAT%2BKHSDD_DONGHA_2025.pdf/e0a64b42-971e-9956-8e65-5fc250e53088?t=1729934216774#page=26','2024','thành phố Đông Hà là thành phố tỉnh lỵ của tỉnh Quảng Trị'), 'tỉnh Tây Ninh':('thành phố Tây Ninh','https://quyhoach.xaydung.gov.vn/Images/editor/files/TM%20QHPK%203%20TP%20TAY%20NINH.pdf#page=15','2021','đây là thành phố tỉnh lỵ của tỉnh'), 'tỉnh Đồng Tháp':('thành phố Cao Lãnh','https://thuongmaibiengioimiennui.gov.vn/data/files/T%E1%BB%89nh%20%C4%90%E1%BB%93ng%20Th%C3%A1p%20%28dx%29.pdf#page=5','2023','Cao Lãnh (Tỉnh lỵ)')}
rows=[]
for u in units:
 m=u['type']=='merged_new'; n=u['subject']; c=u['clause']; old=[x for x in roles if m and x['role']=='old' and x['article1_clause']==c and x['name'].casefold()==n.casefold()]; assert not m or len(old)==1
 t=None
 if n in t1:
  value,link,date,quote=t1[n]; t={'value':value,'place_type':'thành phố','relation':'tỉnh lỵ','url':link,'source_date':date,'quote':quote,'role_id':old[0]['temp_id'],'status':'documented_old_role_not_new_subject'}
 p={'value':areas[c-1],'place_type':'địa bàn đơn vị cũ cấp tỉnh','relation':'trung tâm hành chính' if c==9 else 'trung tâm chính trị - hành chính','url':url,'source_date':'2025-06-11','status':'planned_not_verified_at_T2'} if m else None
 x={'subject':n,'group':u['type'],'subject_role_id':u['subject_temp_id'],'same_name_old_role_id':old[0]['temp_id'] if old else None,'old_units':u['old_units'],'t1_old_role':t,'t2_verified':None,'t2_proposal':p,'statuses':['identity_pending','relation_pending','evidence_pending'] if m else ['relation_pending','evidence_pending'],'effective_date':None,'updated_candidate':False,'updated_eligible':False,'source5_dedup_status':'not_checked','reason':'Chưa xác minh đủ mốc, quan hệ, địa danh và ngày; phương án chưa chứng minh giá trị T2.'}
 if n=='tỉnh Lào Cai': x['t2_observation']={'value':'Yên Bái','relation':'trung tâm chính trị - hành chính','source_date':'2025-07-17','url':'https://vov.gov.vn/lao-cai-du-kien-di-chuyen-hon-2000-can-bo-ve-trung-tam-tinh-moi-dtnew-1083361?keyDevice=true','quote':'Trung tâm chính trị - hành chính tỉnh mới tại Yên Bái','status':'2025_observation_t2_persistence_unverified'}
 rows.append(x)
assert len(rows)==34 and sum(x['group']=='merged_new' for x in rows)==23
paths=[inv,ids,B/'source2/202_2025_QH15.pdf',R/'MINTQA-VI - tuần 5.pdf',R/'DINH_HUONG_MINTQA_VI.md']
h={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
(O/'administrative_centre_review.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8')
(O/'updated_candidates.jsonl').write_text('',encoding='utf8')
summary={'records':34,'merged':23,'unmerged':11,'t1_old_role_documented':3,'t1_subject_verified':0,'t2_verified':0,'both_endpoints_verified':0,'true_changes_verified':0,'unchanged_verified':0,'identity_pending':23,'relation_pending':34,'evidence_pending':34,'source_conflict':0,'updated_candidates':0,'updated_eligible':0,'both_verified_qids':0,'precise_change_date':0,'need_review':34,'status_counts_overlap':True,'input_sha256':h}
(O/'manifest.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
assert all(hashlib.sha256((R/p).read_bytes()).hexdigest()==v for p,v in h.items())
print(json.dumps(summary,ensure_ascii=True))