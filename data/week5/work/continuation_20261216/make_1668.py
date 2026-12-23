from pathlib import Path
s=Path('data/week5/work/continuation_20261216/nq1663_batch.py').read_text(encoding='utf8');a=s.index('expected=');b=s.index('\ndef norm',a)
s=s[:a]+'''expected={4:[('phường An Bình','whole'),('xã Mỹ Khánh','whole'),('phường Long Tuyền','partial')],6:[('phường An Thới','whole'),('phường Bình Thủy','whole'),('phường Bùi Hữu Nghĩa','remainder')],14:[('phường Trung Kiên','whole'),('phường Thuận Hưng','whole'),('phường Thốt Nốt','partial')],15:[('phường Thuận An (quận Thốt Nốt)','whole'),('phường Thới Thuận','whole'),('phường Thốt Nốt','remainder')]}
'''+s[b:]
s=s.replace('1663','1668').replace('nq1668_three_clauses.jsonl','nq1668_four_clauses.jsonl');Path('data/week5/work/continuation_20261216/nq1668_batch.py').write_text(s,encoding='utf8')
