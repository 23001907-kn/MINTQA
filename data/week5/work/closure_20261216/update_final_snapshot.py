from pathlib import Path
p=Path('data/week5/delivery_current/summary.py');s=p.read_text(encoding='utf8');a="Dump 2022: ít nhất 69.500 bài / 2.459.065 câu; EOF chưa đạt.";b="Dump 2022: 107.000 bài / 2.994.342 câu; EOF chưa đạt.";assert a in s;s=s.replace(a,b);p.write_text(s,encoding='utf8')
