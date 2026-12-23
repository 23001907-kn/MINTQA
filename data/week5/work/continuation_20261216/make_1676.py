from pathlib import Path
s=Path('data/week5/work/continuation_20261216/nq1663_batch.py').read_text(encoding='utf8');a=s.index('expected=');b=s.index('\ndef norm',a)
s=s[:a]+'''expected={118:[('xã Cư Yên','whole'),('xã Liên Sơn','whole'),('xã Cao Sơn (huyện Lương Sơn)','remainder')],119:[('thị trấn Mai Châu','whole'),('xã Nà Phòn','whole'),('xã Thành Sơn','whole'),('xã Tòng Đậu','whole'),('xã Đồng Tân','partial')],122:[('xã Cun Pheo','whole'),('xã Hang Kia','whole'),('xã Pà Cò','whole'),('xã Đồng Tân','remainder')],146:[('phường Dân Chủ','whole'),('phường Thái Bình','whole'),('phường Thống Nhất','whole'),('xã Vầy Nưa','remainder')]}
'''+s[b:]
s=s.replace('1663','1676').replace('len(evidence)==12','len(evidence)==16').replace('nq1676_three_clauses.jsonl','nq1676_four_clauses.jsonl');Path('data/week5/work/continuation_20261216/nq1676_batch.py').write_text(s,encoding='utf8')
