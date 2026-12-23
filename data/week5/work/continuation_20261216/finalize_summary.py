from pathlib import Path
p=Path('data/week5/delivery_current/summary.py');s=p.read_text(encoding='utf8');a=" e.insert(11, 'Dump 2022: ít nhất 40.500 bài / 2.053.650 câu; EOF chưa đạt.')";assert a in s;s=s.replace(a," e.insert(11, 'Dump 2022: 48.500 bài / 2.210.011 câu; EOF chưa đạt.')");p.write_text(s,encoding='utf8')
