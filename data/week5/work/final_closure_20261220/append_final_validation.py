from pathlib import Path
p=Path('data/week5/TIEN_DO.md')
with p.open('a',encoding='utf8') as f:f.write('\n- Sau thay đổi nguồn 3, regression đầy đủ chạy lại: 246 PASS trong 60,98 giây. PDF 4 trang, 107 dòng đối chiếu với script; manifest và hash đã được cập nhật.\n')
