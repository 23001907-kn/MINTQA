from pathlib import Path
p=Path('data/week5/delivery_current/summary.py');s=p.read_text(encoding='utf8')
a=" e.insert(9, 'NQ 1660: rà 18 tín hiệu trong 5 khoản, thêm 18 candidate.')"
b=" e.insert(11, 'Dump 2022: ít nhất 13.500 bài / 1.074.971 câu; EOF chưa đạt.')"
assert a in s and b in s
s=s.replace(a," e.insert(9, 'Rà thêm 136 tín hiệu, bổ sung 136 candidate có nguồn.')")
s=s.replace(b," e.insert(11, 'Dump 2022: ít nhất 25.500 bài / 1.649.643 câu; EOF chưa đạt.')")
p.write_text(s,encoding='utf8')
