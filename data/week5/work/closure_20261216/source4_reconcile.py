"""Conservative endpoint reconciliation of the 14 ministries in NQ 176."""
import pathlib,json,hashlib,collections
W=pathlib.Path('data/week5');O=W/'work/closure_20261216'; source=W/'source4'; structural=W/'source3/176_2025_QH15.txt'
B=source/'members_before_march.txt';A=source/'members.txt'; old=B.read_text(encoding='utf8');new=A.read_text(encoding='utf8');law=structural.read_text(encoding='utf8')
u1='https://chinhphu.vn/thanh-vien-chinh-phu-qua-cac-thoi-ky-68352?governId=3138';u2='https://chinhphu.vn/thanh-vien-chinh-phu-qua-cac-thoi-ky-68352?governId=3614';u3='https://xaydungchinhsach.chinhphu.vn/danh-sach-thanh-vien-chinh-phu-nhiem-ky-2021-2026-119240829163921063.htm'
data=[
('Quốc phòng','Phan Văn Giang','Phan Văn Giang','UNCHANGED',None),
('Công an','Lương Tam Quang','Lương Tam Quang','UNCHANGED',None),
('Giáo dục và Đào tạo','Nguyễn Kim Sơn','Nguyễn Kim Sơn','UNCHANGED',None),
('Tư pháp','Nguyễn Hải Ninh','Nguyễn Hải Ninh','UNCHANGED',None),
('Y tế','Đào Hồng Lan','Đào Hồng Lan','UNCHANGED',None),
('Ngoại giao','Bùi Thanh Sơn','Lê Hoài Trung','UPDATED_CANDIDATE',None),
('Nội vụ','Phạm Thị Thanh Trà','Đỗ Thanh Bình','UNRESOLVED_WITH_REASON','Bộ cùng tên có hợp nhất; cần chứng minh tính liên tục của chủ thể pháp lý.'),
('Tài chính','Nguyễn Văn Thắng','Nguyễn Văn Thắng','UNRESOLVED_WITH_REASON','Bộ cùng tên có hợp nhất; chưa chốt danh tính chủ thể.'),
('Công Thương','Nguyễn Hồng Diên',None,'UNRESOLVED_WITH_REASON','Danh sách ghi người cũ đến 20/12/2025 và người quyền từ 20/12; chưa chứng minh có/không người chính thức tại T2.'),
('Nông nghiệp và Môi trường',None,'Trần Đức Thắng','NOT_SAME_T1_MINISTRY','Bộ mới từ hai bộ cũ; không gán bộ trưởng T1 của một tiền thân cho bộ mới.'),
('Xây dựng','Nguyễn Thanh Nghị','Trần Hồng Minh','UNRESOLVED_WITH_REASON','Bộ cùng tên hợp nhất; chưa chứng minh cùng chủ thể tại hai mốc.'),
('Văn hóa, Thể thao và Du lịch','Nguyễn Văn Hùng','Nguyễn Văn Hùng','UNRESOLVED_WITH_REASON','Tiếp nhận chức năng sau sắp xếp; chưa kết luận danh tính pháp lý.'),
('Khoa học và Công nghệ','Huỳnh Thành Đạt','Nguyễn Mạnh Hùng','UNRESOLVED_WITH_REASON','Bộ cùng tên hợp nhất; chưa chứng minh cùng chủ thể tại hai mốc.'),
('Dân tộc và Tôn giáo',None,'Đào Ngọc Dung','NOT_SAME_T1_MINISTRY','Bộ lần đầu thành lập; không đồng nhất với Ủy ban Dân tộc T1.'),
]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();out=[]
for name,before,after,status,reason in data:
 assert name in law and (before is None or before in old) and (after is None or after in new), name
 row={'ministry_t2':'Bộ '+name,'t1_official_minister':before,'t2_official_minister':after,'classification':status,'reason':reason,'t1_roster_url':u1,'t1_2024_roster_url':u3,'t2_roster_url':u2,'roster_before_sha256':sha(B),'roster_after_sha256':sha(A),'structure_sha256':sha(structural),'intermediate_official_ministers':[] if status in ('UNCHANGED','UPDATED_CANDIDATE') else None,'acting_values':[],'effective_date':None,'benchmark_verified':False}
 if name=='Ngoại giao':row.update(effective_date='2025-10-25',acting_values=[{'person':'Lê Hoài Trung','from':'2025-08-29','until':'2025-10-25','role':'quyền, không tính là Bộ trưởng chính thức'}],appointment_url='https://xaydungchinhsach.chinhphu.vn/tieu-su-dong-chi-le-hoai-trung-bo-truong-bo-ngoai-giao-11925102514533108.htm',existing_fact_id='s4-05b-foreign-001')
 if name=='Công Thương':row['acting_values']=[{'person':'Lê Mạnh Hùng','from':'2025-12-20','role':'quyền, không tính là Bộ trưởng chính thức'}]
 if name=='Nông nghiệp và Môi trường':row.update(t2_predecessor_official_minister='Đỗ Đức Duy',acting_values=[{'person':'Trần Đức Thắng','from':'2025-07-17','until':'2025-10-25','role':'quyền'}],additional_url='https://xaydungchinhsach.chinhphu.vn/trien-khai-de-an-thanh-lap-bo-nong-nghiep-va-moi-truong-119250220121252904.htm')
 if name=='Dân tộc và Tôn giáo':row['additional_url']='https://xaydungchinhsach.chinhphu.vn/cong-bo-nghi-quyet-thanh-lap-bo-dan-toc-va-ton-giao-119250301233526827.htm'
 out.append(row)
assert len(out)==14 and len({r['ministry_t2'] for r in out})==14
(O/'source4_t2_ministries_reconciled.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8')
print(collections.Counter(x['classification'] for x in out))

