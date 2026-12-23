from pathlib import Path
s=Path('data/week5/work/continuation_20261216/nq1660_batch.py').read_text(encoding='utf8'); a=s.index('expected=');b=s.index('\ndef norm',a)
s=s[:a]+'''expected={14:[('xã Tân Mỹ','whole'),('xã Tân Phú (huyện Thanh Bình)','whole'),('thị trấn Thanh Bình','whole'),('xã Tân Thạnh (huyện Thanh Bình)','partial')],15:[('xã Phú Lợi','whole'),('xã Tân Thạnh (huyện Thanh Bình)','remainder')],17:[('xã Tân Bình','whole'),('xã Tân Hòa (huyện Thanh Bình)','whole'),('xã Tân Quới','whole'),('xã Tân Huề','whole'),('xã Tân Long','whole'),('xã Phú Thuận B','remainder')]}
''' + s[b:]
s=s.replace('1660','1663').replace('len(evidence)==18','len(evidence)==12').replace('nq1663_five_clauses.jsonl','nq1663_three_clauses.jsonl')
Path('data/week5/work/continuation_20261216/nq1663_batch.py').write_text(s,encoding='utf8')
