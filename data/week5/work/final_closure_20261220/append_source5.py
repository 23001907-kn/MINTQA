from pathlib import Path
p=Path('data/week5/TIEN_DO.md')
with p.open('a',encoding='utf8') as f:
 f.write('''\n- Bổ sung candidate Updated Chủ tịch UBND tỉnh Lạng Sơn: Hồ Tiến Thiệu tại T1, Nguyễn Cảnh Toàn tại T2; Quyết định 2359/QĐ-TTg có hiệu lực 24/10/2025. Chưa chốt danh sách nhân sự trung gian hay C1–C5. Phạm vi nguồn 5 có 1 fact unique theo hồ sơ Lạng Sơn và 3 ngày có căn cứ trong phạm vi đã rà. Tổng candidate 13.828; có 3.864 fact định danh hai đầu theo phạm vi.\n- Sau thay đổi nguồn 5, regression đầy đủ 247 PASS trong 49,04 giây; PDF 4 trang và 108 dòng đối chiếu script. Manifest và hash cuối tại `work/final_closure_20261220/manifest.json`.\n''')
