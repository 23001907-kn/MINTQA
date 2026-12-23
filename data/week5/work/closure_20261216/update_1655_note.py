from pathlib import Path
p=Path('data/week5/delivery_current/summary.py');s=p.read_text(encoding='utf8');a="NQ 1655: 61/63 khoản khớp tập tên; danh tính chưa chốt.";b="NQ 1655: 61 khớp tên; 2 có nguồn địa bàn bổ trợ.";assert a in s;s=s.replace(a,b);p.write_text(s,encoding='utf8')
