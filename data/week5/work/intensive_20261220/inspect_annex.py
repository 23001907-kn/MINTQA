from pathlib import Path
import re,collections
w=Path('data/week5/work/intensive_20261220');a={}
for p in w.glob('annex_*.txt'):
 for line in p.read_text(encoding='utf8').splitlines():
  m=re.match(r'L(\d+): (.*)',line)
  if m:a[int(m.group(1))]=m.group(2)
print('lines',len(a),'min,max',min(a),max(a),'missing',len(set(range(4482))-set(a)))
print('headings',[(i,s) for i,s in sorted(a.items()) if re.search(r'(?:TỈNH|THÀNH PHỐ)',s) and re.search(r'\d{2}\.',s)][:40]);print('table sample',[(i,s) for i,s in sorted(a.items()) if re.search(r'\d{5}',s)][:5])
