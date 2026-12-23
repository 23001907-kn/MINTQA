from pathlib import Path
s=Path('data/week5/work/continuation_20261216/nq1663_batch.py').read_text(encoding='utf8');a=s.index('expected=');b=s.index('\ndef norm',a)
s=s[:a]+'''expected={9:[('xã Nà Tăm','whole'),('xã Bản Bo','whole')],23:[('xã Nậm Hăn','whole'),('xã Nậm Cuổi','whole')],27:[('xã Nậm Chà','whole'),('xã Mường Mô','whole')],28:[('xã Vàng San','whole'),('xã Hua Bum','whole')],30:[('xã Pa Vệ Sủ','whole'),('xã Bum Nưa','whole')],32:[('xã Nậm Khao','whole'),('xã Mường Tè','whole')],33:[('xã Ka Lăng','whole'),('xã Thu Lũm','whole')],34:[('xã Tá Bạ','whole'),('xã Pa Ủ','whole')]}
'''+s[b:]
s=s.replace('1663','1670').replace('len(evidence)==12','len(evidence)==16').replace('nq1670_three_clauses.jsonl','nq1670_eight_clauses.jsonl');Path('data/week5/work/continuation_20261216/nq1670_batch.py').write_text(s,encoding='utf8')
