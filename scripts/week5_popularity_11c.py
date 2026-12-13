import argparse,bz2,collections,hashlib,json,pathlib,time,xml.etree.ElementTree as ET,psutil,re,sys
from src.week5_popularity_11c import clean,make_index,spans,matched_pairs,reference_pairs
P=pathlib.Path('data/week5/runs/prompt11c_20261210');S=pathlib.Path('data/week5/runs/prompt11a_20261209/sample.jsonl'); M=pathlib.Path('data/week5/runs/prompt11b_20261209/entity_metadata.jsonl');D=pathlib.Path('data/week34_vietnam/viwiki-20261101-pages-articles.xml.bz2');expected='b655a3ad9c5284c4d8e5196476acf5be7f70ac3e1946613175fcc3d5ba3c1521';dh='5df7ad2f3d57c30f7990bebeb573d94722a181e87d7f373083bd85c8e7c82c9f'
parser=argparse.ArgumentParser();parser.add_argument('--limit',type=int,default=3000);parser.add_argument('--resume',action='store_true');parser.add_argument('--output',default=str(P));args=parser.parse_args();P=pathlib.Path(args.output);P.mkdir(parents=True,exist_ok=True)
assert hashlib.sha256(S.read_bytes()).hexdigest()==expected
h=hashlib.sha256()
with D.open('rb') as dump_file:
 for chunk in iter(lambda:dump_file.read(8*1024*1024),b''):h.update(chunk)
if h.hexdigest()!=dh:raise SystemExit('Dump hash mismatch; refusing scan or resume')
rows=[json.loads(s) for s in S.read_text(encoding='utf8').splitlines()];meta={x['qid']:x for x in map(json.loads,M.read_text(encoding='utf8').splitlines())};auto,aliases=make_index(meta)
pairs=collections.defaultdict(list)
for i,r in enumerate(rows):pairs[r['subject_qid']].append((r['object_qid'],i))
qid_amb=set().union(*(v for v in aliases.values() if len(v)>1));qid_safe={q for ids in aliases.values() if len(ids)==1 for q in ids};facts=[]
for r in rows:
 qs=[r['subject_qid'],r['object_qid']];missing=any(not any(q in v for v in aliases.values()) for q in qs);no_unique=any(q not in qid_safe for q in qs);mixed=any(q in qid_amb for q in qs)
 facts.append({'fact_id':r['fact_id'],'subject_qid':qs[0],'object_qid':qs[1],'missing_alias':missing,'no_unique_alias':no_unique,'has_ambiguous_alias':mixed,'alias_review':'mixed_unique_and_ambiguous' if mixed and not no_unique else 'unresolved_no_unique' if no_unique else 'unique_in_sample','used_aliases':{q:sorted(k for k,v in aliases.items() if q in v and len(v)==1) for q in qs},'excluded_aliases':{q:sorted(k for k,v in aliases.items() if q in v and len(v)>1) for q in qs}})
(P/'alias_policy.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in facts),encoding='utf8')
ck=P/'checkpoint.json';state=json.loads(ck.read_text(encoding='utf8')) if args.resume and ck.exists() else {'pages':0,'sentences':0,'counts':[0]*len(rows),'examples':{},'extracted_cases':{},'errors':[],'skipped_sections':0,'elapsed_seconds':0,'cpu_seconds':0,'peak_rss':0,'input_sha256':expected,'dump_sha256':dh,'complete':False}
if not args.resume and ck.exists():raise SystemExit('Checkpoint exists; use --resume, no overwrite')
assert state['input_sha256']==expected and state['dump_sha256']==dh and len(state['counts'])==len(rows)
assert not state['complete'];prev=state['pages'];base_elapsed=state['elapsed_seconds'];base_cpu=state['cpu_seconds'];start=time.monotonic();cpu=time.process_time();process=psutil.Process();count=0;ns='{http://www.mediawiki.org/xml/export-0.11/}'
def checkpoint():
 state['elapsed_seconds']=base_elapsed+time.monotonic()-start;state['cpu_seconds']=base_cpu+time.process_time()-cpu
 tmp=P/'checkpoint.tmp';tmp.write_text(json.dumps(state,ensure_ascii=False),encoding='utf8');tmp.replace(ck)
with bz2.open(D,'rb') as f:
 context=ET.iterparse(f,events=('start','end'));_,root=next(context)
 for ev,e in context:
  if ev!='end' or e.tag!=ns+'page':continue
  if e.findtext(ns+'ns')=='0' and e.find(ns+'redirect') is None:
   count+=1
   if count>prev:
    raw=e.findtext(ns+'revision/'+ns+'text') or '';title=e.findtext(ns+'title');pid=e.findtext(ns+'id')
    try:
     text,skipped=clean(raw);state['skipped_sections']+=skipped
     for sentence in re.split(r'[.!?]+|\n+',text):
      sentence=sentence.strip()
      if not sentence:continue
      state['sentences']+=1;hits=spans(sentence,auto)
      for i in matched_pairs(hits,pairs):
       state['counts'][i]+=1
       if rows[i]['fact_id'] not in state['examples'] and len(state['examples'])<40:state['examples'][rows[i]['fact_id']]={'pageid':pid,'title':title,'sentence':sentence[:600]}
     if title in ('Thành phố Hồ Chí Minh','Tiếng Việt'):
      lines=raw.splitlines();wanted=[s[:1000] for s in lines if ('ĐẠI HỌC QUỐC GIA HÀ NỘI' in s or ('Việt Nam' in s and ('Hà Nội' in s or '<ref' in s)))][:10]
      state['extracted_cases'][title]={'pageid':pid,'raw_snippets':wanted,'clean_excerpt':text[:1600]}
    except Exception as ex:state['errors'].append({'pageid':pid,'title':title,'error':repr(ex)})
    state['pages']=count;state['peak_rss']=max(state['peak_rss'],process.memory_info().rss)
    if count%500==0:
     checkpoint();print('pages',count,'sentences',state['sentences'],'elapsed',round(time.monotonic()-start,1),'rss',state['peak_rss'],flush=True)
  e.clear();root.clear()
  if count>=args.limit:break
 else:state['complete']=True
checkpoint();print('checkpoint',state['pages'],'complete',state['complete'],'errors',len(state['errors']),flush=True)
