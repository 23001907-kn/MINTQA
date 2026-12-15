import bz2,xml.etree.ElementTree as ET,pathlib,json,collections,sys
sys.path.insert(0,str(pathlib.Path.cwd()))
from scripts import week5_popularity_11e as e
p=pathlib.Path('data/week5/work/task3_historical_probe_20261213');f=p/'viwiki-20220501-pages-articles.xml.bz2.part'
rows=[json.loads(x) for x in e.S.read_text(encoding='utf8').splitlines()]
meta={x['qid']:x for x in map(json.loads,e.M.read_text(encoding='utf8').splitlines())};auto,aliases=e.make_index(meta);pairs=collections.defaultdict(list)
for i,r in enumerate(rows):pairs[r['subject_qid']].append((r['object_qid'],i))
ns='{http://www.mediawiki.org/xml/export-0.10/}';parser=ET.XMLPullParser(events=('end',));dec=bz2.BZ2Decompressor();c=collections.Counter();n=0;sent=0;total=0
with f.open('rb') as z:
 while n<100:
  buf=z.read(65536)
  if not buf:break
  total+=len(buf)
  out=dec.decompress(buf)
  if not out:continue
  parser.feed(out)
  for _,page in parser.read_events():
   if page.tag!=ns+'page':continue
   if page.findtext(ns+'ns')=='0' and page.find(ns+'redirect') is None:
    raw=page.findtext(ns+'revision/'+ns+'text') or '';text,_=e.clean(raw)
    for x in e.SENTENCES.split(text):
     x=x.strip()
     if not x:continue
     sent+=1;lh,sh=e.extract_dual(x,auto)
     for i in e.optimized(lh,pairs,'legacy'):c[i]+=1
    n+=1
   page.clear()
   if n>=100:break
result={'snapshot':'2022-05-01','xml_namespace':ns,'parser':'scripts.week5_popularity_11e cleaner+legacy matcher','valid_articles':n,'sentences':sent,'compressed_bytes_read':total,'facts_with_match':len(c),'eof':False,'fact_pop_historical_official':None,'note':'Chỉ là phép thử trên file tải chưa hoàn chỉnh, không suy zero hoặc fact_pop toàn corpus.'}
(p/'stream_preview.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps(result,ensure_ascii=False),flush=True)
