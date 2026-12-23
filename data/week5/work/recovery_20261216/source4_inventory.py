import json,pathlib,hashlib,unicodedata
W=pathlib.Path('data/week5'); O=W/'work/recovery_20261216'; s=W/'source4'; before=s/'members_before_march.txt'; after=s/'members.txt'; urls=['https://vanban.chinhphu.vn/thanh-vien-chinh-phu-qua-cac-thoi-ky-68352?governId=3138','https://vanban.chinhphu.vn/thanh-vien-chinh-phu-qua-cac-thoi-ky-68352?governId=3614']
# Source observations only: dated entitlement and legal continuity still require validation.
data=[('Quốc phòng','Phan Văn Giang','Phan Văn Giang'),('Công an','Lương Tam Quang','Lương Tam Quang'),('Giáo dục và Đào tạo','Nguyễn Kim Sơn','Nguyễn Kim Sơn'),('Ngoại giao','Bùi Thanh Sơn','Lê Hoài Trung'),('Nội vụ','Phạm Thị Thanh Trà','Đỗ Thanh Bình'),('Tư pháp','Nguyễn Hải Ninh','Nguyễn Hải Ninh'),('Tài chính','Nguyễn Văn Thắng','Nguyễn Văn Thắng'),('Công Thương','Nguyễn Hồng Diên',None),('Nông nghiệp và Môi trường',None,'Trần Đức Thắng'),('Xây dựng','Nguyễn Thanh Nghị','Trần Hồng Minh'),('Văn hóa, Thể thao và Du lịch','Nguyễn Văn Hùng','Nguyễn Văn Hùng'),('Khoa học và Công nghệ','Huỳnh Thành Đạt','Nguyễn Mạnh Hùng'),('Y tế','Đào Hồng Lan','Đào Hồng Lan'),('Dân tộc và Tôn giáo',None,'Đào Ngọc Dung')]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest(); a=unicodedata.normalize('NFC',before.read_text(encoding='utf8')); b=unicodedata.normalize('NFC',after.read_text(encoding='utf8')); out=[]
for name,x,y in data:
 assert name in b and (x is None or x in a) and (y is None or y in b)
 note='Danh sách nhiệm kỳ ghi mốc và thời gian; chưa chứng minh đầy đủ ngày nhậm chức, giá trị trung gian, tính liên tục pháp lý của bộ hoặc Updated.'
 if name=='Công Thương': note+=' Nguồn ghi Nguyễn Hồng Diên đến 20/12/2025; Lê Mạnh Hùng là quyền từ 20/12, không tính quyền là chính thức; trạng thái chức vụ tại T2 cần văn bản gốc.'
 if x is None: note+=' Tên bộ không hiện trong danh sách trước tháng 3; không tự gán tiền thân là cùng chủ thể.'
 out.append({'ministry_t2':'Bộ '+name,'holder_t1_observed':x,'holder_t2_observed':y,'status':'UNRESOLVED','source_before':str(before),'source_before_sha256':sha(before),'source_after':str(after),'source_after_sha256':sha(after),'source_urls':urls,'intermediate_values':None,'effective_date':None,'note':note})
(O/'source4_14_ministries_preliminary.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8');print('ministry rows',len(out),'all retain unresolved')

