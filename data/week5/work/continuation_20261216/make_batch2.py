from pathlib import Path
p=Path('data/week5/work/continuation_20261216/nq1660_batch.py');s=p.read_text(encoding='utf8')
a=s.index('expected=');b=s.index('\ndef norm',a)
s=s[:a]+'''expected={77:[('thị trấn Hai Riêng','whole'),('xã Ea Trol','whole'),('xã Sông Hinh','whole'),('xã Ea Bia','remainder')],90:[('phường 1','whole'),('phường 2','whole'),('phường 4','whole'),('phường 5','whole'),('phường 7','whole'),('phường 9','partial'),('xã Hòa An (huyện Phú Hòa)','remainder'),('xã Hòa Trị','remainder')],91:[('xã An Phú','whole'),('xã Hòa Kiến','whole'),('xã Bình Kiến','whole'),('phường 9','remainder')],95:[('phường Hòa Hiệp Trung','whole'),('phường Hòa Hiệp Nam','whole'),('phường Hòa Hiệp Bắc','remainder')]}
''' + s[b:]
s=s.replace('len(evidence)==18','len(evidence)==19').replace('nq1660_five_clauses.jsonl','nq1660_four_clauses.jsonl')
Path('data/week5/work/continuation_20261216/nq1660_second_batch.py').write_text(s,encoding='utf8')
