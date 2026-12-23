import pathlib,json,hashlib
W=pathlib.Path('data/week5');p=W/'work/closure_20261216/source4_t2_ministries_reconciled.jsonl';rows=[json.loads(s) for s in p.read_text(encoding='utf8').splitlines()]
old=[('Lao động - Thương binh và Xã hội','Đào Ngọc Dung','Bộ Nội vụ'),('Giao thông vận tải','Trần Hồng Minh','Bộ Xây dựng'),('Thông tin và Truyền thông','Nguyễn Mạnh Hùng','Bộ Khoa học và Công nghệ'),('Nông nghiệp và Phát triển nông thôn','Lê Minh Hoan','Bộ Nông nghiệp và Môi trường'),('Kế hoạch và Đầu tư','Nguyễn Chí Dũng','Bộ Tài chính'),('Tài nguyên và Môi trường','Đỗ Đức Duy','Bộ Nông nghiệp và Môi trường')]
before=(W/'source4/members_before_march.txt').read_text(encoding='utf8');out=[]
for name,minister,after in old:
 assert name in before and minister in before
 out.append({'ministry_t1':'Bộ '+name,'t1_official_minister':minister,'t2_name_in_14_ministries':False,'receiving_or_merged_ministry':after,'classification':'UNRESOLVED_WITH_REASON','reason':'Không còn tên trong cơ cấu 14 bộ; cần tài liệu chốt danh tính pháp lý thay vì đồng nhất với bộ tiếp nhận.','t1_roster_url':'https://chinhphu.vn/thanh-vien-chinh-phu-qua-cac-thoi-ky-68352?governId=3138','restructure_url':'https://datafiles.chinhphu.vn/cpp/files/duthaovbpl/.bqp.duthaonghidinhs.pdf','t2_structure_file':str(W/'source3/176_2025_QH15.txt')})
(W/'work/closure_20261216/source4_t1_only_ministries.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in out),encoding='utf8')
print('T2',len(rows),'T1-only',len(out),'T1 ministries',len([r for r in rows if r['t1_official_minister']])+len(out))
