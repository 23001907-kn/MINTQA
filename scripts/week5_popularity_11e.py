"""Streaming dual-policy lexical fact_pop. Pilot counts are not official.
Resume re-reads the bz2 stream from the beginning and skips committed XML pages.
"""
import argparse,bz2,collections,hashlib,json,pathlib,re,time,xml.etree.ElementTree as ET
import psutil
from src.week5_popularity_11c import clean,make_index
from src.week5_popularity_11d import extract_dual,optimized,reference
S=pathlib.Path('data/week5/runs/prompt11a_20261209/sample.jsonl');M=pathlib.Path('data/week5/runs/prompt11b_20261209/entity_metadata.jsonl');D=pathlib.Path('data/week34_vietnam/viwiki-20261101-pages-articles.xml.bz2');DEFAULT=pathlib.Path('data/week5/runs/prompt11e_20261210');EXPECTED='b655a3ad9c5284c4d8e5196476acf5be7f70ac3e1946613175fcc3d5ba3c1521';EXPECTED_DUMP='5df7ad2f3d57c30f7990bebeb573d94722a181e87d7f373083bd85c8e7c82c9f';VERSION='11e-dual-v1';NS='{http://www.mediawiki.org/xml/export-0.11/}';SENTENCES=re.compile(r'[.!?]+|\n+')
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(8*1024*1024),b''):h.update(chunk)
 return h.hexdigest()
def hashes():
 return {'sample':sha(S),'dump':sha(D),'metadata':sha(M),'pipeline':sha(pathlib.Path(__file__)),'cleaner':sha(pathlib.Path('src/week5_popularity_11c.py')),'matcher':sha(pathlib.Path('src/week5_popularity_11d.py'))}
def atomic(path,obj):
 temp=path.with_suffix('.tmp');temp.write_text(json.dumps(obj,ensure_ascii=False),encoding='utf8');temp.replace(path)
def run(output,limit,resume,verify_reference=False):
 output.mkdir(parents=True,exist_ok=True);ck=output/'checkpoint.json';hs=hashes()
 if hs['sample']!=EXPECTED or hs['dump']!=EXPECTED_DUMP:raise RuntimeError('sample/dump SHA256 differs from locked input')
 rows=[json.loads(x) for x in S.read_text(encoding='utf8').splitlines()];assert len(rows)==1000
 if verify_reference and any(r['subject_qid']==r['object_qid'] for r in rows):raise RuntimeError('reference shortcut requires distinct subject/object')
 meta={x['qid']:x for x in map(json.loads,M.read_text(encoding='utf8').splitlines())};auto,aliases=make_index(meta);pairs=collections.defaultdict(list)
 for i,r in enumerate(rows):pairs[r['subject_qid']].append((r['object_qid'],i))
 if resume:
  if not ck.exists():raise RuntimeError('checkpoint missing')
  state=json.loads(ck.read_text(encoding='utf8'))
  if state['hashes']!=hs or state['algorithm_version']!=VERSION:raise RuntimeError('checkpoint input/code hash mismatch')
  if state['eof']:raise RuntimeError('checkpoint already EOF')
 else:
  if ck.exists():raise RuntimeError('checkpoint already exists; use --resume')
  state={'algorithm_version':VERSION,'hashes':hs,'policies':['legacy_compatible','strict_experimental'],'pages_total':0,'pages_eligible':0,'sentences':0,'counts':{'legacy_compatible':[0]*len(rows),'strict_experimental':[0]*len(rows)},'evidence':{'legacy_compatible':{},'strict_experimental':{}},'parser_errors':[],'eof':False,'complete_valid':False,'reference_checked_sentences':0,'reference_disagreements':0,'wall_seconds':0.0,'cpu_seconds':0.0,'peak_rss_bytes':0,'resume_method':'decompress from start then skip committed XML pages; not instant'}
 start=time.monotonic();cpu=time.process_time();basewall=state['wall_seconds'];basecpu=state['cpu_seconds'];skip=state['pages_total'];xmlpages=0;proc=psutil.Process();timings={}
 def checkpoint():
  state['wall_seconds']=basewall+time.monotonic()-start;state['cpu_seconds']=basecpu+time.process_time()-cpu;atomic(ck,state)
 with bz2.open(D,'rb') as f:
  it=ET.iterparse(f,events=('start','end'));_,root=next(it)
  while True:
   try:ev,e=next(it)
   except StopIteration:state['eof']=True;break
   if ev!='end' or e.tag!=NS+'page':continue
   xmlpages+=1
   if xmlpages<=skip:e.clear();root.clear();continue
   if e.findtext(NS+'ns')=='0' and e.find(NS+'redirect') is None:
    title=e.findtext(NS+'title');pid=e.findtext(NS+'id');raw=e.findtext(NS+'revision/'+NS+'text') or ''
    try:
     text,_=clean(raw);local=collections.Counter();local_ev={};nsent=0;checked=0;diff=0
     for pos,sentence in enumerate(SENTENCES.split(text)):
      sentence=sentence.strip()
      if not sentence:continue
      nsent+=1;lh,sh=extract_dual(sentence,auto)
      for name,policy,hit in [('legacy_compatible','legacy',lh),('strict_experimental','strict',sh)]:
       got=optimized(hit,pairs,policy)
       if verify_reference and len(hit)>1:
        ref=reference(hit,rows,policy);checked+=1
        if got!=ref:diff+=1
       for i in got:
        local[(name,i)]+=1
        if rows[i]['fact_id'] not in state['evidence'][name] and (name,i) not in local_ev:
         r=rows[i];local_ev[(name,i)]={'pageid':pid,'title':title,'sentence_index':pos,'sentence':sentence[:500],'subject_alias_spans':[list(z) for z in hit.get(r['subject_qid'],[])],'object_alias_spans':[list(z) for z in hit.get(r['object_qid'],[])]}
     for (name,i),num in local.items():state['counts'][name][i]+=num
     for (name,i),evidence in local_ev.items():state['evidence'][name][rows[i]['fact_id']]=evidence
     state['sentences']+=nsent;state['reference_checked_sentences']+=checked;state['reference_disagreements']+=diff
    except Exception as ex:state['parser_errors'].append({'pageid':pid,'title':title,'error':repr(ex)})
    state['pages_eligible']+=1
   state['pages_total']=xmlpages;state['peak_rss_bytes']=max(state['peak_rss_bytes'],proc.memory_info().rss)
   if state['pages_eligible'] and state['pages_eligible']%500==0 and e.findtext(NS+'ns')=='0' and e.find(NS+'redirect') is None:
    checkpoint();print('eligible',state['pages_eligible'],'xml',xmlpages,'sentences',state['sentences'],'seconds',round(time.monotonic()-start,1),'errors',len(state['parser_errors']),flush=True)
   e.clear();root.clear()
   if limit and state['pages_eligible']>=limit:break
 state['complete_valid']=bool(state['eof'] and not state['parser_errors'] and not state['reference_disagreements']);checkpoint()
 # Independent output names separate formal metric from incomplete partial counts.
 result=[]
 for i,r in enumerate(rows):
  q=(r['subject_qid'],r['object_qid']);known=all(any(qid in v for v in aliases.values()) for qid in q)
  record={'fact_id':r['fact_id'],'subject_qid':q[0],'object_qid':q[1],'results':{}}
  for name in state['policies']:
   # Quality approval, alias completeness and historical alias validity are unresolved.
   reason='missing_alias' if not known else 'scan_incomplete' if not state['eof'] else 'method_validation_pending'
   record['results'][name]={'partial_count':state['counts'][name][i],'fact_pop_2026':None,'status':reason,'evidence':state['evidence'][name].get(r['fact_id'])}
  result.append(record)
 atomic(output/'fact_results.json',result)
 print('done',state['pages_eligible'],'eof',state['eof'],'ref_diff',state['reference_disagreements'],'errors',len(state['parser_errors']),flush=True)
 return state
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',default=str(DEFAULT));p.add_argument('--limit',type=int,default=3000);p.add_argument('--resume',action='store_true');p.add_argument('--reference',action='store_true');a=p.parse_args();run(pathlib.Path(a.output),a.limit,a.resume,a.reference)
