import ahocorasick,bz2,collections,hashlib,json,pathlib,re,time,unicodedata,xml.etree.ElementTree as ET,sys,psutil,mwparserfromhell
R=pathlib.Path('data/week5/runs/prompt11b_20261209');sample=pathlib.Path('data/week5/runs/prompt11a_20261209/sample.jsonl');dump=pathlib.Path('data/week34_vietnam/viwiki-20261101-pages-articles.xml.bz2')
assert hashlib.sha256(sample.read_bytes()).hexdigest()=='b655a3ad9c5284c4d8e5196476acf5be7f70ac3e1946613175fcc3d5ba3c1521'
rows=[json.loads(x) for x in sample.read_text(encoding='utf8').splitlines()];meta={x['qid']:x for x in map(json.loads,(R/'entity_metadata.jsonl').read_text(encoding='utf8').splitlines())}
tones=set('\u0300\u0301\u0303\u0309\u0323');word=re.compile(r'[\w\u0300-\u036f]+',re.UNICODE)
def normal(s):
 s=unicodedata.normalize('NFD',s.casefold())
 return word.sub(lambda m:''.join(c for c in m.group() if c not in tones)+''.join(c for c in m.group() if c in tones),s)
def isword(c):return c.isalnum() or c=='_' or unicodedata.category(c).startswith('M')
alias=collections.defaultdict(set)
for q,m in meta.items():
 for n in [m['label_vi'],m['viwiki_sitelink']]+m['aliases_vi']:
  n=normal((n or '').strip())
  if len(n)>=3:alias[n].add(q)
a=ahocorasick.Automaton()
for k,v in alias.items():a.add_word(k,(k,v))
a.make_automaton();amb={q for s in alias.values() if len(s)>1 for q in s}
pairs=collections.defaultdict(list)
for i,x in enumerate(rows):pairs[x['subject_qid']].append((x['object_qid'],i))
def matches(text):
 found=set();s=normal(text)
 for end,(key,ids) in a.iter(s):
  start=end-len(key)+1
  if start>0 and isword(s[start-1]):continue
  if end+1<len(s) and isword(s[end+1]):continue
  found.update(ids)
 return found
start=time.monotonic();counts=[0]*len(rows);examples={};n_pages=0;n_sent=0;ns='{http://www.mediawiki.org/xml/export-0.11/}';limit=int(sys.argv[1]) if len(sys.argv)>1 else 3000
with bz2.open(dump,'rb') as f:
 ctx=ET.iterparse(f,events=('start','end'));_,root=next(ctx)
 for ev,elem in ctx:
  if ev!='end' or elem.tag!=ns+'page':continue
  if elem.findtext(ns+'ns')=='0' and elem.find(ns+'redirect') is None:
   raw=elem.findtext(ns+'revision/'+ns+'text') or '';title=elem.findtext(ns+'title');n_pages+=1
   plain=mwparserfromhell.parse(raw).strip_code(normalize=True,collapse=True)
   for sentence in re.split(r'[.!?]+|\n+',plain):
    if not sentence.strip():continue
    n_sent+=1;found=matches(sentence)
    for q in found:
     for obj,i in pairs.get(q,[]):
      if obj in found:
       counts[i]+=1
       if i not in examples:examples[i]={'title':title,'sentence':sentence[:500]}
   if n_pages%500==0: print('pages',n_pages,'sentences',n_sent,'elapsed',round(time.monotonic()-start,1),'ram_available',psutil.virtual_memory().available,flush=True)
  elem.clear();root.clear()
  if n_pages>=limit:break
elapsed=time.monotonic()-start
out={'sample_sha256':hashlib.sha256(sample.read_bytes()).hexdigest(),'pages_scanned':n_pages,'sentences_scanned':n_sent,'elapsed_seconds':elapsed,'pages_per_second':n_pages/elapsed,'complete':False,'limit':limit,'partial_match_counts_unverified':counts,'caution':'Counts are provisional and may include false positives from ambiguous aliases and citation text; not mathematical lower bounds and not final fact_pop.','examples':{rows[i]['fact_id']:v for i,v in examples.items()},'ambiguous_qids':sorted(amb),'alias_keys':len(alias),'method':'mwparserfromhell strip_code before direct whole-word alias matching, NFD tone order preserving, regex sentence splitting; redirect pages excluded; page scan partial; aliases as available in metadata circa 2026, not exhaustive','ram_available_end':psutil.virtual_memory().available}
(R/'pilot_scan.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8');print('done',n_pages,n_sent,round(elapsed,2),'hits',len(examples),flush=True)
