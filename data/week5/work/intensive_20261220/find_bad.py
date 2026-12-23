from pathlib import Path
import re
w=Path('data/week5/work/intensive_20261220');a={}
for p in w.glob('annex_*.txt'):
 for line in p.read_text(encoding='utf8').splitlines():
  m=re.match(r'L(\d+): (.*)',line)
  if m:a[int(m.group(1))]=m.group(2)
for i,s in sorted(a.items()):
 if 2497<=i<2628 and ('|' in s or '<td>' in s) and not (re.search(r'\|\s*\d{5}\s*\|',s) or re.search(r'<td>\s*\d{5}\s*</td>',s) or any(x in s for x in ['Mã số','Tên đơn vị','---'])):print(i,s)
