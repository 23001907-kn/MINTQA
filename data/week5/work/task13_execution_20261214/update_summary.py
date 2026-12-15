from pathlib import Path
p=Path('data/week5/work/task13_execution_20261214/stage/summary.py'); lines=p.read_text(encoding='utf8').splitlines()
for i,s in enumerate(lines):
 if 'e.insert(3,' in s: lines[i]=" e.insert(3, '1.354 tín hiệu: 5 khớp cũ; 27 + 146 bổ sung tạm từ NQ 1656;')"
 if 'e.insert(4,' in s: lines[i]=" e.insert(4, '  1.322 chưa chốt dedup; 146 đã trích, QID và New còn chờ.')"
p.write_text('\n'.join(lines)+'\n',encoding='utf8')
