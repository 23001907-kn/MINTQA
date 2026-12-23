from pathlib import Path
s=Path('data/week5/work/continuation_20261216/nq1663_batch.py').read_text(encoding='utf8');a=s.index('expected=');b=s.index('\ndef norm',a)
s=s[:a]+'''expected={28:[('xã Chỉ Đạo','whole'),('xã Minh Hải','whole'),('xã Lạc Đạo','partial')],29:[('xã Việt Hưng','whole'),('xã Lương Tài','whole'),('xã Đại Đồng','whole'),('xã Đình Dù','remainder'),('xã Lạc Đạo','remainder')],95:[('phường Lam Sơn','whole'),('xã Phú Cường','whole'),('xã Hùng Cường','whole'),('xã Bảo Khê','whole'),('xã Ngọc Thanh','remainder')]}
'''+s[b:]
s=s.replace('1663','1666').replace('len(evidence)==12','len(evidence)==13');Path('data/week5/work/continuation_20261216/nq1666_batch.py').write_text(s,encoding='utf8')
