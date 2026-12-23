from pathlib import Path
p=Path('data/week5/delivery_current/summary.py');s=p.read_text(encoding='utf8')
a=" e.insert(9, 'Nguồn 4: lập bảng 14 bộ T2; ngày và danh tính chưa chốt.')"
b=" e.insert(10, 'Dump 2022: 5.000 bài / 465.817 câu; EOF chưa đạt.')"
assert a in s and b in s
s=s.replace(a," e.insert(9, 'NQ 1660: rà 18 tín hiệu trong 5 khoản, thêm 18 candidate.')\n e.insert(10, 'Nguồn 4: lập bảng 14 bộ T2; ngày và danh tính chưa chốt.')")
s=s.replace(b," e.insert(11, 'Dump 2022: ít nhất 13.500 bài / 1.074.971 câu; EOF chưa đạt.')")
p.write_text(s,encoding='utf8')
