import ahocorasick,bz2,csv,json,re,unicodedata,xml.etree.ElementTree as ET,time,hashlib
from pathlib import Path
from collections import defaultdict,Counter
import mwparserfromhell
p=Path('data/week34_vietnam');dump=p/'viwiki-20261101-pages-articles.xml.bz2';facts=list(csv.DictReader((p/'fact_pairs_candidate.csv').open(encoding='utf-8-sig')))
expected=1165020800
if not dump.exists() or dump.stat().st_size!=expected:raise SystemExit('Dump incomplete; do not compute')
h=hashlib.md5()
with dump.open('rb') as f:
 for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
if h.hexdigest()!='62cf2f70c26601ac4723759d2cf6d8b5':raise SystemExit('Dump checksum mismatch')
tones=set('\u0300\u0301\u0303\u0309\u0323'); word=re.compile(r'[\w\u0300-\u036f]+',re.UNICODE)
def normal(s):
 s=unicodedata.normalize('NFD',s.casefold())
 def fix(m):
  a=m.group();return ''.join(ch for ch in a if ch not in tones)+''.join(ch for ch in a if ch in tones)
 return word.sub(fix,s)
entities={}
for f in (p/'popularity_raw').glob('entities_*.json'):entities.update(json.loads(f.read_text(encoding='utf-8')).get('entities',{}))
alias=defaultdict(set)
for x in facts:
 for kind in ['subject','object']:
  q=x[kind+'_qid'];e=entities.get(q,{})
  names=[x[kind+'_vi'],e.get('labels',{}).get('vi',{}).get('value','')]+[a.get('value','') for a in e.get('aliases',{}).get('vi',[])]
  for n in names:
   k=normal(n.strip())
   if len(k)>=3:alias[k].add(q)
ac=ahocorasick.Automaton()
for k,v in alias.items():ac.add_word(k,(k,v))
ac.make_automaton()
table={}
for i in range(0x2000):
 c=chr(i);d=unicodedata.normalize('NFD',c);f=unicodedata.normalize('NFC',''.join(x for x in d if x not in tones))
 if f!=c:table[i]=f
def pre_fold(s):return unicodedata.normalize('NFC',s.casefold()).translate(table)
pre_alias=defaultdict(set)
for row in facts:
 for part in ('subject','object'):
  q=row[part+'_qid'];e=entities.get(q,{})
  for n in [row[part+'_vi'],e.get('labels',{}).get('vi',{}).get('value','')]+[v.get('value','') for v in e.get('aliases',{}).get('vi',[])]:
   if len(n.strip())>=3:pre_alias[pre_fold(n.strip())].add(q)
pre=ahocorasick.Automaton()
for k,v in pre_alias.items():pre.add_word(k,v)
pre.make_automaton();pairmap=defaultdict(list)
for i,x in enumerate(facts):pairmap[x['subject_qid']].append((x['object_qid'],i))
checkpoint=p/'fact_pop_checkpoint.json'
state=json.loads(checkpoint.read_text(encoding='utf8')) if checkpoint.exists() else {}
facts_sha256=hashlib.sha256((p/'fact_pairs_candidate.csv').read_bytes()).hexdigest()
if state.get('facts_sha256',facts_sha256)!=facts_sha256:raise SystemExit('Checkpoint belongs to different facts')
counts=state.get('counts',[0]*len(facts)); resume_pages=state.get('pages',0); resume_sentences=state.get('sentences',0)
if len(counts)!=len(facts):raise SystemExit('Checkpoint does not match facts')
ns='{http://www.mediawiki.org/xml/export-0.11/}';pages=0;sentences=resume_sentences;start=time.monotonic()
def wch(c):return c.isalnum() or c=='_' or unicodedata.category(c).startswith('M')
with bz2.open(dump,'rb') as inp:
 for event,elem in ET.iterparse(inp,events=('end',)):
  if not elem.tag.endswith('}page'):continue
  if elem.findtext(ns+'ns')!='0' or elem.find(ns+'redirect') is not None:elem.clear();continue
  raw=elem.findtext(ns+'revision/'+ns+'text') or '';pages+=1
  if pages<=resume_pages:elem.clear();continue
  if pages%1000==0:
   tmp=checkpoint.with_suffix('.tmp');tmp.write_text(json.dumps({'pages':pages-1,'sentences':sentences,'counts':counts,'facts_sha256':facts_sha256}),encoding='utf8');tmp.replace(checkpoint)
   print('pages',pages,'seconds',round(time.monotonic()-start),flush=True)
  if raw:
   maybe=set()
   for end,ids in pre.iter(pre_fold(raw)):maybe.update(ids)
   if not any(obj in maybe for subject in maybe for obj,_ in pairmap.get(subject,[])):
    elem.clear();continue
   likely=False
   for chunk in re.split(r'[.!?]+|\n+',raw):
    ids=set()
    for _,hit in pre.iter(pre_fold(chunk)):ids.update(hit)
    if any(obj in ids for subject in ids for obj,_ in pairmap.get(subject,[])):
     likely=True;break
   if not likely:
    elem.clear();continue
   plain=mwparserfromhell.parse(raw).strip_code(normalize=True,collapse=True)
   for sentence in re.split(r'[.!?]+|\n+',plain):
    if not sentence.strip():continue
    ids=set()
    for _,hit in pre.iter(pre_fold(sentence)):ids.update(hit)
    if not any(obj in ids for subject in ids for obj,_ in pairmap.get(subject,[])):continue
    s=normal(sentence);found=set()
    for end,(key,ids) in ac.iter(s):
     begin=end-len(key)+1
     if begin>0 and wch(s[begin-1]):continue
     if end+1<len(s) and wch(s[end+1]):continue
     found.update(ids)
    if len(found)>1:
     for subject in found:
      for obj,i in pairmap.get(subject,[]):
       if obj in found:counts[i]+=1
    sentences+=1
  elem.clear()
  if pages%50000==0:print('pages',pages,'sentences',sentences,'seconds',round(time.monotonic()-start),flush=True)
for row,n in zip(facts,counts):row['fact_pop']=n;row['status']='computed_current_dump_candidate_unverified'
with (p/'fact_pop_20261101.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=facts[0].keys());w.writeheader();w.writerows(facts)
(p/'fact_pop_metadata.json').write_text(json.dumps({'dump_date':'2026-11-01','md5':h.hexdigest(),'pages':pages,'sentences':sentences,'facts':len(facts),'alias_keys':len(alias),'ambiguous_alias_keys':sum(len(v)>1 for v in alias.values()),'method':'raw text same-segment prefilter; mwparserfromhell strip_code; regex sentence split; Unicode tone-position normalization; whole-word aliases; potential missed matches due to markup; cooccurrence does not verify relation'},indent=2),encoding='utf-8')
print('done',pages,sentences,len(facts),flush=True)
