from pathlib import Path
import re
w=Path('data/week5/work/intensive_20261220');a={}
for p in w.glob('annex_*.txt'):
 for line in p.read_text(encoding='utf8').splitlines():
  m=re.match(r'L(\d+): (.*)',line)
  if m:a[int(m.group(1))]=m.group(2)
for i,s in sorted(a.items()):
 if re.search('đặc khu|đảo',s,re.I): print(i,s)
