import pathlib,bz2,xml.etree.ElementTree as ET,json
D=pathlib.Path('data/week34_vietnam/viwiki-20261101-pages-articles.xml.bz2');P=pathlib.Path('data/week5/runs/prompt11c_20261210');ns='{http://www.mediawiki.org/xml/export-0.11/}';out=[]
with bz2.open(D,'rb') as f:
 c=ET.iterparse(f,events=('start','end'));_,root=next(c)
 for ev,e in c:
  if ev=='end' and e.tag==ns+'page':
   if e.findtext(ns+'id')=='39':
    raw=e.findtext(ns+'revision/'+ns+'text') or ''
    for target in ['ĐẠI HỌC QUỐC GIA HÀ NỘI','Đại học Quốc gia Thành phố Hồ Chí Minh']:
     idx=raw.find(target); start=raw.rfind('\n',0,idx)+1;end=raw.find('\n',idx);out.append({'pageid':'39','title':'Thành phố Hồ Chí Minh','target':target,'wikitext_line':raw[start:end if end>=0 else len(raw)] if idx>=0 else None})
    break
   e.clear();root.clear()
(P/'actual_wikitext_cases.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8');print([(x['target'],str(x['wikitext_line'])[:400]) for x in out])
