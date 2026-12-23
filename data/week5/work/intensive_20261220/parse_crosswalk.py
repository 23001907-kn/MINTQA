import json,pathlib,re,csv,collections
w=pathlib.Path('data/week5/work/intensive_20261220');lines={};conflicts=[]
for path in w.glob('crosswalk_*.txt'):
 for line in path.read_text(encoding='utf8').splitlines():
  m=re.match(r'L(\d+): (.*)',line)
  if m:
   i=int(m.group(1));v=m.group(2)
   if i in lines and lines[i]!=v:conflicts.append(i)
   lines[i]=v
print('unique lines',len(lines),'missing',len(set(range(10619))-set(lines)),'conflicts',len(conflicts)); missing=sorted(set(range(10619))-set(lines));print('missing first',missing[:30])
head=next(csv.reader([lines[0].lstrip('\ufeff')]));rows=[];failed=[]
for i in sorted(lines):
 if not i:continue
 try:
  v=next(csv.reader([lines[i]]))
  if len(v)!=len(head):failed.append(i);continue
  rows.append(dict(zip(head,v),source_line=i))
 except csv.Error:failed.append(i)
print('parsed',len(rows),'failed',failed[:15]);(w/'crosswalk_reference.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8');(w/'crosswalk_gaps.json').write_text(json.dumps({'missing_lines':missing,'conflicts':conflicts,'invalid':failed},indent=2)+'\n',encoding='utf8')
