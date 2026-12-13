import bz2,collections,hashlib,json,pathlib,psutil,re,time,xml.etree.ElementTree as ET,difflib,argparse
import mwparserfromhell
from src.week5_popularity_11c import clean,make_index,normal
from src.week5_popularity_11d import extract_spans,extract_dual,optimized,reference
R=pathlib.Path('data/week5/runs/prompt11d_20261210');D=pathlib.Path('data/week34_vietnam/viwiki-20261101-pages-articles.xml.bz2');S=pathlib.Path('data/week5/runs/prompt11a_20261209/sample.jsonl');M=pathlib.Path('data/week5/runs/prompt11b_20261209/entity_metadata.jsonl');B=pathlib.Path('data/week5/runs/prompt11b_20261209/pilot_scan.json');C=pathlib.Path('data/week5/runs/prompt11c_20261210/checkpoint.json')
p=argparse.ArgumentParser();p.add_argument('--limit',type=int,default=3000);p.add_argument('--output',default=str(R));p.add_argument('--dual',action='store_true');args=p.parse_args();R=pathlib.Path(args.output);R.mkdir(parents=True,exist_ok=True)
if (R/'benchmark.json').exists():raise SystemExit('Existing output; refusing overwrite')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(S)=='b655a3ad9c5284c4d8e5196476acf5be7f70ac3e1946613175fcc3d5ba3c1521'
rows=[json.loads(x) for x in S.read_text(encoding='utf8').splitlines()];assert all(x['subject_qid']!=x['object_qid'] for x in rows), 'Reference optimization requires no self-pairs';meta={x['qid']:x for x in map(json.loads,M.read_text(encoding='utf8').splitlines())};auto,aliases=make_index(meta);pairs=collections.defaultdict(list)
for i,r in enumerate(rows):pairs[r['subject_qid']].append((r['object_qid'],i))
b=json.loads(B.read_text(encoding='utf8'));c=json.loads(C.read_text(encoding='utf8'));lost=[i for i,(x,y) in enumerate(zip(b['partial_match_counts_unverified'],c['counts'])) if x>0 and y==0];assert len(lost)==46
bytitle=collections.defaultdict(list)
for i in lost:
 ev=b['examples'].get(rows[i]['fact_id']);
 if ev:bytitle[ev['title']].append((i,ev['sentence']))
valpath=pathlib.Path('data/week5/runs/prompt11c_20261210/validation_cases.jsonl');val=[json.loads(x) for x in valpath.read_text(encoding='utf8').splitlines()]
for x in val:bytitle[x['title']].append((next(i for i,r in enumerate(rows) if r['fact_id']==x['fact_id']),x['old_sentence']))
counts={k:[0]*len(rows) for k in ('legacy','strict')};disagree={k:0 for k in counts};examples={};evidence={};errors=[];section=0;sentences=0;pages=0; proc=psutil.Process();peak=0; wall=time.monotonic();cpu=time.process_time();timer=collections.Counter();xml_ns='{http://www.mediawiki.org/xml/export-0.11/}';sentence_re=re.compile(r'[.!?]+|\n+')
parse_original=mwparserfromhell.parse
def parse_timed(*a,**kw):
 t=time.perf_counter()
 try:return parse_original(*a,**kw)
 finally:timer['wikitext_parse']+=time.perf_counter()-t
mwparserfromhell.parse=parse_timed
with bz2.open(D,'rb') as file:
 ctx=ET.iterparse(file,events=('start','end'));_,root=next(ctx)
 while True:
  t=time.perf_counter()
  try:ev,e=next(ctx)
  except StopIteration:break
  timer['read_decompress_xml']+=time.perf_counter()-t
  if ev!='end' or e.tag!=xml_ns+'page':continue
  if e.findtext(xml_ns+'ns')=='0' and e.find(xml_ns+'redirect') is None:
   raw=e.findtext(xml_ns+'revision/'+xml_ns+'text') or '';title=e.findtext(xml_ns+'title');pid=e.findtext(xml_ns+'id');pages+=1
   try:
    prior=timer['wikitext_parse'];t=time.perf_counter();text,n=clean(raw);duration=time.perf_counter()-t;timer['clean_excluding_parse']+=max(0,duration-(timer['wikitext_parse']-prior));section+=n
    t=time.perf_counter();ss=[z.strip() for z in sentence_re.split(text) if z.strip()];timer['split_sentences']+=time.perf_counter()-t;sentences+=len(ss)
    for sentence in ss:
     if args.dual:
      t=time.perf_counter();lh,sh=extract_dual(sentence,auto);timer['alias_dual']+=time.perf_counter()-t
     for policy in ('legacy','strict'):
      if args.dual:hit=lh if policy=='legacy' else sh
      else:
       t=time.perf_counter();hit=extract_spans(sentence,auto,policy);timer['alias_'+policy]+=time.perf_counter()-t
      t=time.perf_counter();got=optimized(hit,pairs,policy);dt=time.perf_counter()-t;timer['pair_'+policy]+=dt
      if len(hit)>1:
       timer['pair_candidate_'+policy]+=dt
       t=time.perf_counter();ref=reference(hit,rows,policy);timer['reference_'+policy]+=time.perf_counter()-t
       if got!=ref:disagree[policy]+=1
      for i in got:
       counts[policy][i]+=1
       if len(examples)<60 and (policy,rows[i]['fact_id']) not in examples:examples[(policy,rows[i]['fact_id'])]={'pageid':pid,'title':title,'sentence':sentence[:500]}
    if title in bytitle:
     rawlines=raw.splitlines()
     for i,oldsentence in bytitle[title]:
      # Similarity locates candidate evidence only: not proof of the exact original sentence.
      oldnorm=normal(oldsentence.strip()); tokens=set(oldnorm.split()); score=lambda line:len(tokens.intersection(normal(line[:2000]).split())); rawline=max(rawlines,key=score,default='');cleanline=max(ss,key=score,default='')
      key=rows[i]['fact_id'];hitL=extract_spans(oldsentence,auto,'legacy');hitS=extract_spans(oldsentence,auto,'strict');evidence[key]={'fact_id':key,'pageid':pid,'title':title,'old_sentence':oldsentence,'nearest_wikitext_line':rawline[:3000],'raw_similarity':difflib.SequenceMatcher(None,normal(rawline[:2000]),oldnorm,autojunk=False).ratio(),'nearest_clean_sentence':cleanline[:1200],'clean_similarity':difflib.SequenceMatcher(None,normal(cleanline[:2000]),oldnorm,autojunk=False).ratio(),'legacy_alias_spans':{q:hitL.get(q,[]) for q in [rows[i]['subject_qid'],rows[i]['object_qid']]},'strict_alias_spans':{q:hitS.get(q,[]) for q in [rows[i]['subject_qid'],rows[i]['object_qid']]}}
   except Exception as ex:errors.append({'pageid':pid,'title':title,'error':repr(ex)})
   peak=max(peak,proc.memory_info().rss)
   if pages%500==0:print('pages',pages,'elapsed',round(time.monotonic()-wall,1),'rss',peak,flush=True)
  e.clear();root.clear()
  if pages>=args.limit:break
elapsed=time.monotonic()-wall;result={'pages':pages,'sentences':sentences,'elapsed_seconds':elapsed,'cpu_seconds':time.process_time()-cpu,'peak_rss_bytes':peak,'components_seconds':dict(timer),'counts':counts,'reference_disagreements':disagree,'errors':errors,'complete':False,'seed_sample_sha256':sha(S),'alias_policy_pending':True,'evidence_count':len(evidence),'note':'All timings are combined same-run legacy+strict+reference and evidence, not independent throughput benchmarks; read/XML stages separately measured; parser parse and cleanup residual are nested separated estimates.'}
t=time.perf_counter();(R/'lost_evidence.jsonl').write_text(''.join(json.dumps({'fact_id':rows[i]['fact_id'],'old_example':b['examples'].get(rows[i]['fact_id']),'retrieval':evidence.get(rows[i]['fact_id'])},ensure_ascii=False)+'\n' for i in lost),encoding='utf8');(R/'all_evidence.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf8');(R/'examples.json').write_text(json.dumps([{'policy':k[0],'fact_id':k[1],**v} for k,v in examples.items()],ensure_ascii=False,indent=2),encoding='utf8');timer['evidence_write']+=time.perf_counter()-t;result['components_seconds']=dict(timer);(R/'benchmark.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print('done',pages,'sentences',sentences,'seconds',round(elapsed,2),'evidence',len(evidence),'disagree',disagree,flush=True)
