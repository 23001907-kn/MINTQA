import pathlib,re,json,collections,unicodedata,html
w=pathlib.Path('data/week5/work/intensive_20261220');a={}
for path in w.glob('annex_*.txt'):
 for line in path.read_text(encoding='utf8').splitlines():
  m=re.match(r'L(\d+): (.*)',line)
  if m:a[int(m.group(1))]=m.group(2)
assert len(a)==4482,(len(a),len(set(range(4482))-set(a)))
norm=lambda s:re.sub(r'\s+',' ',unicodedata.normalize('NFC',html.unescape(s)).casefold()).strip().rstrip('.')
province=None;records=[];heads=[]
for i,s in sorted(a.items()):
 h=re.search(r'(\d{2})\.\s*(TỈNH|THÀNH PHỐ)\s+([^<]+)',s)
 if h:
  name=h.group(3).replace('*','').replace('#','').strip();province=norm(name);heads.append((i,h.group(1),province));continue
 m=re.search(r'\|\s*\.?(\d{5})\.?\s*\|\s*(.+?)\s*\|',s) or re.search(r'<td>\s*(\d{5})\s*</td>\s*<td>\s*(.+?)\s*</td>',s)
 if m and province:
  code,name=m.groups();name=re.sub('<[^>]+>','',name).strip();records.append({'province':province,'administrative_code':code,'official_name':name,'line':i})
(w/'nso_annex_parsed.json').write_text(json.dumps({'headings':heads,'records':records},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('heads',len(heads),'rows',len(records),'codes',len({r['administrative_code'] for r in records}),'duplicates',sum(v-1 for v in collections.Counter(r['administrative_code'] for r in records).values() if v>1));print('counts',collections.Counter(x['province'] for x in records));print('headings',heads[:4])
