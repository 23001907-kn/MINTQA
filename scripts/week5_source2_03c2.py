"""03C.2 bounded evidence inventory; no automatic verification of endpoint persistence."""
import hashlib,json
from pathlib import Path
from datetime import date
R=Path(__file__).resolve().parents[1]; B=R/'data/week5'; O=B/'runs/prompt03c2_20261208'
P=[B/'runs/prompt03a_20261208/province_inventory.jsonl',B/'runs/prompt03a_20261208/updated_candidates.jsonl',B/'runs/prompt03b_20261208/identity_final.jsonl',B/'runs/prompt03c1_20261208/administrative_centre_review.jsonl',R/'MINTQA-VI - tuần 5.pdf',R/'DINH_HUONG_MINTQA_VI.md']
def read(p): return [json.loads(s) for s in p.read_text(encoding='utf-8') .splitlines() if s]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
secretaries=['Hầu A Lềnh','Trịnh Việt Hùng','Trịnh Xuân Trường','Trương Quốc Huy','Nguyễn Hồng Thái','Nguyễn Hữu Nghĩa','Lê Tiến Châu','Đặng Xuân Phong','Nguyễn Văn Phương','Lê Ngọc Quang','Hồ Văn Niên','Thái Đại Ngọc','Nghiêm Xuân Than','Y Thanh Hà Niê KĐăm','Lương Nguyễn Minh Triết','Trần Lưu Quang','Vũ Hồng Văn','Nguyễn Văn Quyết','Lê Quang Tùng','Trần Văn Lâu','Ngô Chí Cường','Nguyễn Hồ Hải','Nguyễn Tiến Hải','Quản Minh Cường','Trần Tiến Dũng','Nguyễn Duy Lâm','Lê Minh Ngân','Hoàng Quốc Khánh','Nguyễn Đức Trung','Vũ Đại Thắng','Nguyễn Doãn Anh','Hoàng Văn Nghiệm','Bùi Thị Minh Hoài','Nguyễn Đình Trung']
initial=['Hầu A Lềnh','Trịnh Xuân Trường','Trịnh Việt Hùng','Đặng Xuân Phong','Nguyễn Văn Gấu','Nguyễn Hữu Nghĩa','Lê Tiến Châu','Trương Quốc Huy','Lê Ngọc Quang','Nguyễn Văn Quảng','Bùi Thị Quỳnh Vân','Hồ Quốc Dũng','Nghiêm Xuân Thành','Y Thanh Hà Niê K’đăm','Nguyễn Đình Trung','Nguyễn Văn Nên','Vũ Hồng Văn','Nguyễn Văn Quyết','Đỗ Thanh Bình','Ngô Chí Cường','Lê Quốc Phong','Nguyễn Hồ Hải','Nguyễn Tiến Hải','Quản Minh Cường','Trần Quốc Cường','Nguyễn Duy Lâm','Giàng Páo Mỷ','Hoàng Văn Nghiệm','Nguyễn Đức Trung','Vũ Đại Thắng','Nguyễn Doãn Anh','Hoàng Quốc Khánh','Bùi Thị Minh Hoài','Lê Trường Lưu']
chairs=['Phan Huy Ngọc','Trần Huy Tuấn','Phạm Hoàng Sơn','Trần Duy Đông','Vương Quốc Tuấn','Nguyễn Khắc Thận','Lê Ngọc Châu','Phạm Quang Ngọc','Trần Phong','Lương Nguyễn Minh Triết','Nguyễn Hoàng Giang','Phạm Anh Tuấn','Trần Quốc Nam','Hồ Văn Mười','Tạ Anh Tuấn','Nguyễn Văn Được','Võ Tấn Đức','Nguyễn Văn Út','Trần Văn Lâu','Lữ Quang Ngời','Trần Trí Quang','Phạm Thành Ngại','Hồ Văn Mừng']
U0='https://xaydungchinhsach.chinhphu.vn/danh-sach-34-bi-thu-tinh-uy-bi-thu-thanh-uy-119250630105635824.htm'; U1='https://xaydungchinhsach.chinhphu.vn/danh-sach-34-bi-thu-tinh-uy-thanh-uy-nhiem-ky-2025-2030-11925101823150225.htm'; U2='https://xaydungchinhsach.chinhphu.vn/danh-sach-chu-tich-pho-chu-tich-ubnd-cac-tinh-thanh-pho-moi-sau-sap-xep-sap-nhap-11925062507103735.htm'
def main():
 h={str(p.relative_to(R)):sha(p) for p in P}; inv=read(P[0]); prev=read(P[1]); ids=read(P[2]); assert len(inv)==34 and len(prev)==2 and len(ids)==75 and sum(x['qid_status']=='qid_conflict' for x in ids)==46
 O.mkdir(parents=True,exist_ok=False); out=[]
 for i,u in enumerate(inv):
  new=u['type']=='merged_new'
  for job in ['bí thư tỉnh/thành ủy','chủ tịch UBND']:
   o={'province':u['subject'],'group':u['type'],'province_role_id':u['subject_temp_id'],'old_roles':u['old_units'],'office':job,'t1_status':'not_applicable_new_entity' if new else 'evidence_pending','t1':None,'t2':None,'t2_status':'evidence_pending','observations':[],'status':['evidence_pending'],'intermediate_values':[],'history_complete':False,'effective_date':None,'provenance_potential_sources':['2','5'],'source5_duplicate_status':'potential_not_checked','why_pending':'Chưa kiểm tra quyết định đầy đủ, tính liên tục đến T2 và thay đổi cuối năm.'}
   if job.startswith('bí thư'):
    o['observations']=[{'name':initial[i],'date':'2025-07-20','source_url':U0,'type':'midyear_list','quote':'Bí thư Tỉnh uỷ, Thành uỷ','status':'observed'}, {'name':secretaries[i],'date':'2025-10-30','source_url':U1,'type':'term_list','quote':'Bí thư Tỉnh ủy, Thành ủy nhiệm kỳ 2025-2030','status':'not_verified_at_T2'}]
    if i==12: o['why_pending']+=' Danh sách tháng 10 ghi Nghiêm Xuân Than, khác tên ở danh sách trước; cần đối chiếu bản chính.'
   elif new:
    o['observations']=[{'name':chairs[i],'date':'2025-07-01','source_url':U2,'type':'official_appointment_report','status':'not_verified_at_T2','quote':'chỉ định ... giữ chức vụ Chủ tịch Ủy ban nhân dân'}]
   elif u['subject'] in ['tỉnh Quảng Ninh','tỉnh Cao Bằng']:
    f=next(f for f in prev if f['subject']==u['subject']); o['t1']={'name':f['old_value'],'url':f['t1_evidence'],'status':'observed_not_endpoint_verified'}; o['observations']=[{'name':f['object'],'url':f['event_evidence'],'type':'approval_2025','status':'not_verified_at_T2'}]; o['effective_date']='2025-09-23' if u['subject']=='tỉnh Quảng Ninh' else '2025-06-24'; o['existing_fact_id']=f['fact_id']; o['status'].append('updated_provisional')
   out.append(o)
 assert len(out)==68 and sum(r['group']=='merged_new' for r in out)==46
 for n,rows in [('leadership_review.jsonl',out)]:
  (O/n).write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
 candidates=[]
 for f in prev:
  f['effective_date']='2025-09-23' if 'QUANGNINH' in f['fact_id'] else '2025-06-24'; f['passed_date']=f['effective_date']; f['review_reasons'].append('03c2_endpoint_persistence_and_full_intermediate_review_pending'); candidates.append(f)
 (O/'updated_candidate_review.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in candidates),encoding='utf-8')
 summary={'slots':68,'merged_slots':46,'unmerged_slots':22,'t2_verified':0,'t1_same_subject_verified':0,'both_verified':0,'changed_verified':0,'unchanged_verified':0,'updated_verified':0,'updated_provisional_existing_not_new':2,'evidence_pending':68,'temporary_officeholder_confirmed':0,'source5_possible_overlap_slots':68,'source5_dedup_checked':False,'facts_exact_effective_date_provisional':2,'qid_conflict_roles_03b':46,'input_sha256':h,'note':'Observations and known legal decisions do not prove endpoint; do not count existing candidates twice.'}
 (O/'manifest.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8'); assert all(sha(R/p)==v for p,v in h.items()); print(json.dumps(summary,ensure_ascii=True))
if __name__=='__main__':main()