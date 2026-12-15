import argparse,collections,csv,datetime,hashlib,json,math,pathlib,re
from scipy.stats import spearmanr
R=pathlib.Path('data/week5/runs'); O=pathlib.Path('data/week5/final_delivery'); O.mkdir(exist_ok=True)
def readj(path):
 with pathlib.Path(path).open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def savej(path,items):
 with pathlib.Path(path).open('w',encoding='utf8',newline='\n') as f:
  for x in items:f.write(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n')
def save(path,x):pathlib.Path(path).write_text(json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf8')
def sha(path):
 h=hashlib.sha256()
 with pathlib.Path(path).open('rb') as f:
  for block in iter(lambda:f.read(8*1024*1024),b''):h.update(block)
 return h.hexdigest()
def csvmap(path):
 with open(path,encoding='utf-8-sig',newline='') as f:return {x['qid']:x for x in csv.DictReader(f)}
U={1:R/'prompt07b_20261209/universe_1_v2.jsonl',**{i:R/f'prompt07a_20261209/universe_{i}.jsonl' for i in range(2,6)},**{i:R/f'prompt10a_20261209/universe_{i}.jsonl' for i in (6,7)}}
verdict_files=[R/'prompt07f_20261209/source1_verdicts_final.jsonl',R/'prompt07f_20261209/replay_07e/verdicts.jsonl',R/'prompt07c_20261209/verdicts.jsonl',R/'prompt10a_20261209/verdicts.jsonl']
def construct_candidates():
 verdict={}
 for j,path in enumerate(verdict_files):
  for v in readj(path):
   sid=str(v.get('source_id') or (1 if j==0 else 2)); key=(sid,v['fact_id']);assert key not in verdict;verdict[key]=v
 fields='fact_id source_id domain relation label subject subject_qid object object_qid old_value effective_date passed_date doc_url intermediate_values quote access_date label_source in_sample check_result fail_reason'.split(); merged={}; counts={}
 for sid,path in U.items():
  rows=readj(path);counts[str(sid)]=len(rows)
  for z in rows:
   f=z['fact']; fid=f['fact_id']; assert f['subject'] and f['relation'] and f['object'] and f['label'] in ('New','Updated','KG-new')
   v=verdict.get((str(sid),fid));c={k:f.get(k) for k in fields};c.update({'source_id':str(sid),'source_ids':[str(sid)],'provenance':f.get('provenance') or z.get('provenance') or [], 'original_fact':f,'input_universe':str(path),'checks_by_source':{str(sid):v} if v else {},'in_sample':bool(v),'check_result':v.get('verdict') if v else 'not_checked','fail_reason':(v.get('reason') or v.get('condition_evidence') or v.get('C2')) if v and v.get('verdict')!='PASS' else f.get('fail_reason')})
   if fid in merged:
    prev=merged[fid]; assert all(prev[k]==c[k] for k in ('subject','relation','object','label')),fid
    prev['source_ids'].append(str(sid)); prev['checks_by_source'].update(c['checks_by_source']);prev['in_sample']|=c['in_sample'];prev['provenance']+=c['provenance'];prev['source_id']='|'.join(prev['source_ids'])
   else:merged[fid]=c
 rows=sorted(merged.values(),key=lambda z:z['fact_id']); assert len(rows)==len({x['fact_id'] for x in rows})
 for row in rows:
  verdicts={x.get('verdict') for x in row['checks_by_source'].values() if x.get('verdict')}
  if verdicts: row['check_result']=next(iter(verdicts)) if len(verdicts)==1 else 'conflicting_verdicts'
  if row['in_sample'] and row['check_result']!='PASS': row['fail_reason']={sid:v.get('reason') or v.get('condition_evidence') or v.get('C2') for sid,v in row['checks_by_source'].items()}
 savej(O/'candidate_facts.jsonl',rows);return rows,counts,verdict

def metrics(qid, lang):
 candidates=[pathlib.Path(f'data/week34_vietnam/t1_pageviews/{lang}_{qid}.json'),pathlib.Path(f'data/week34_vietnam/popularity_raw/{lang}views_{qid}.json')];attempted=[]
 for p in candidates:
  if not p.exists():continue
  z=json.loads(p.read_text(encoding='utf8')); obj=z.get('response',z);items=obj.get('items',[]); a={}
  for v in items:
   stamp=str(v.get('timestamp',''))[:6]
   if stamp.startswith('2024') and v.get('project')==lang+'.wikipedia' and v.get('access')=='all-access' and v.get('agent')=='user' and isinstance(v.get('views'),int):a[stamp]=v['views']
  attempted.append({'file':str(p),'valid_months':sorted(a),'http_status':obj.get('_http_status')})
  if set(a)=={f'2024{i:02}' for i in range(1,13)}:return sum(a.values()),{'file':str(p),'months':sorted(a),'article':items[0].get('article'),'note':'single page title; historical redirects/title changes may not be fully covered'}
 return None,{'reason':'no cached valid 12-month series for page title','attempted':attempted}
def wd_history(qid):
 p=pathlib.Path(f'data/week34_vietnam/t1_audit/wd_{qid}.json')
 if not p.exists():return None,{'reason':'no saved historical revision'}
 try:
  data=json.loads(p.read_text(encoding='utf8'));page=data['query']['pages'][0]; rev=page['revisions'][0]; val=json.loads(rev['slots']['main']['content']);assert page['title']==qid and val['id']==qid and rev['timestamp']<='2024-12-31T16:59:59Z'; return len(val.get('sitelinks',{})),{'file':str(p),'revision_id':rev['revid'],'timestamp':rev['timestamp'],'url':'https://www.wikidata.org/w/index.php?oldid='+str(rev['revid'])}
 except (KeyError,IndexError,TypeError,ValueError,AssertionError):return None,{'reason':'cached revision unavailable, incompatible, or after T1','file':str(p)}
def popularity():
 sample=readj(R/'prompt11a_20261209/sample.jsonl'); pp=json.loads((R/'prompt11h_20261210/fact_pop_dump2026_alias_current.json').read_text(encoding='utf8')); assert len(sample)==len(pp)==1000; by={x['fact_id']:x for x in pp}; assert len(by)==1000
 pold=csvmap('data/week34_vietnam/popularity_1000.csv'); cache={};rows=[]
 for x in sample:
  q=x['subject_qid']; c=by[x['fact_id']]; assert q==c['subject_qid'] and x['object_qid']==c['object_qid'] and x['property_id']==c['relation'];
  if q not in cache:
   vi,vp=metrics(q,'vi');en,ep=metrics(q,'en');wd,wp=wd_history(q); prior=pold.get(q,{})
   try:inlinks=int(prior['vi_inlinks_current']) if prior.get('vi_inlinks_status')=='complete' else None
   except (ValueError,KeyError):inlinks=None
   cache[q]={'vi_views_2024':vi,'vi_views_12_months':vi is not None,'vi_views_provenance':vp,'enwiki_views_2024':en,'enwiki_views_provenance':ep,'sitelinks_T1':wd,'sitelinks_T1_provenance':wp,'vi_inlinks':inlinks,'vi_inlinks_measured_date':'2026-12-03' if inlinks is not None else None,'vi_inlinks_provenance':'data/week34_vietnam/popularity_1000.csv' if inlinks is not None else None}
  v={**x,'fact_pop_near_T1':None,'fact_pop_near_T1_missing_reason':'historical full corpus snapshot unavailable or not reconstructed','fact_pop_2026':c['results']['legacy_compatible']['fact_pop_2026'],'fact_pop_2026_strict':c['results']['strict_experimental']['fact_pop_2026'],'fact_pop_2026_status':c['results']['legacy_compatible']['status'],'snapshot_near_T1':None,'snapshot_2026':'2026-11-01','alias_policy':'legacy_compatible; strict_experimental separate','alias_metadata_sha256':'f31699d6bcb237b8a207d854d31681de1bb5447c053fb5b35fac813fcc5b06dd','alias_time_limit':'current aliases; not verified as of snapshot','alias_ambiguous_in_sample':c.get('alias_ambiguous_in_sample'),'context_ambiguous':c.get('context_ambiguous'),'evidence_review':c.get('evidence_review'),'F_R':None,'F_R_missing_reason':'near-T1 fact_pop unavailable','bot_stub':'unknown','bot_stub_missing_reason':'page-creation bot local/global and plain-text T1 evidence not established together','subject_type':x.get('subject_group'),**cache[q]};v['missing_reasons']={k:why for k,why in [('fact_pop_near_T1',v['fact_pop_near_T1_missing_reason']),('fact_pop_2026',c['results']['legacy_compatible']['na_reason']),('F_R',v['F_R_missing_reason']),('vi_views_2024',v['vi_views_provenance'].get('reason')),('vi_inlinks','no verified complete cached measurement' if v['vi_inlinks'] is None else None),('sitelinks_T1',v['sitelinks_T1_provenance'].get('reason')),('enwiki_views_2024',v['enwiki_views_provenance'].get('reason')),('bot_stub',v['bot_stub_missing_reason'])] if why};rows.append(v)
 savej(O/'popularity_results.jsonl',rows);return rows

def matrix(rows):
 keys=['fact_pop_near_T1','vi_views_2024','vi_inlinks','sitelinks_T1','enwiki_views_2024']; rho={};nn={}
 selected=[r for r in rows if r['vi_views_12_months']]
 for x in keys:
  rho[x]={};nn[x]={}
  for y in keys:
   pairs=[(r[x],r[y]) for r in selected if r[x] is not None and r[y] is not None]; nn[x][y]=len(pairs); z=None
   if len(pairs)>=3 and len({a for a,b in pairs})>1 and len({b for a,b in pairs})>1:
    z=float(spearmanr([a for a,b in pairs],[b for a,b in pairs]).statistic); z=z if math.isfinite(z) else None
   rho[x][y]=z
 return {'keys':keys,'rho':rho,'n':nn,'filter':'vi_views 12 months; pairwise complete, fact rows not independent subjects','n_rows':len(selected)}
def analyze_candidates(rows,rawcounts=None):
 out=[]
 for sid in map(str,range(1,8)):
  r=[x for x in rows if sid in x['source_ids']]; vals=[x['checks_by_source'][sid]['verdict'] for x in r if sid in x['checks_by_source']];cnt=collections.Counter(vals);dec=cnt['PASS']+cnt['FAIL'];rate=cnt['PASS']/dec if dec else None
  if dec:
   z=1.959963984540054; den=1+z*z/dec; centre=(rate+z*z/(2*dec))/den; margin=z*math.sqrt(rate*(1-rate)/dec+z*z/(4*dec*dec))/den;wilson=[centre-margin,centre+margin]
  else:wilson=None
  labs=collections.Counter(x['label'] for x in r);out.append({'source_id':sid,'available_raw_rows':(json.loads((R/'prompt07b_20261209/manifest.json').read_text(encoding='utf8'))['n_original'] if sid=='1' else rawcounts.get(sid) if rawcounts else len(r)),'unique_source_fact_ids':len(r),'New':labs['New'],'Updated':labs['Updated'],'KG-new':labs['KG-new'],'qid_both':sum(bool(x['subject_qid'] and x['object_qid']) for x in r),'effective_exact_day':sum(bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}',str(x['effective_date'] or ''))) for x in r),'sampled':len(vals),'PASS':cnt['PASS'],'FAIL':cnt['FAIL'],'UNVERIFIED':cnt['UNVERIFIED'],'decided':dec,'pass_rate':rate,'wilson95':wilson,'projected_yield':len(r)*rate if rate is not None else None})
 return out

def label_summary(rows):
 original=readj(R/'prompt07a_20261209/universe_1.jsonl'); raw1=collections.Counter(z['fact']['label'] for z in original); out=[]
 for sid in map(str,range(1,8)):
  for lab in ['New','Updated','KG-new']:
   rr=[x for x in rows if sid in x['source_ids'] and x['label']==lab]
   if not rr and not (sid=='1' and raw1[lab]):continue
   vs=[x['checks_by_source'][sid]['verdict'] for x in rr if sid in x['checks_by_source']]; c=collections.Counter(vs);n=c['PASS']+c['FAIL'];rate=c['PASS']/n if n else None
   if n:
    z=1.959963984540054;den=1+z*z/n;mid=(rate+z*z/(2*n))/den;d=z*math.sqrt(rate*(1-rate)/n+z*z/(4*n*n))/den;wilson=[mid-d,mid+d]
   else:wilson=None
   out.append({'source_id':sid,'label':lab,'raw_available_universe_rows':raw1[lab] if sid=='1' else len(rr),'unique_source_fact_ids':len(rr),'qid_both':sum(bool(x['subject_qid'] and x['object_qid']) for x in rr),'effective_exact_day':sum(bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}',str(x['effective_date'] or ''))) for x in rr),'sampled':len(vs),'PASS':c['PASS'],'FAIL':c['FAIL'],'UNVERIFIED':c['UNVERIFIED'],'decided':n,'pass_rate':rate,'wilson95':wilson,'projected_yield':len(rr)*rate if rate is not None else None,'events':None})
 return out
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--summarize',action='store_true');args=parser.parse_args()
 if args.summarize:
  rows=readj(O/'candidate_facts.jsonl');summary=label_summary(rows);print(json.dumps(summary,ensure_ascii=False,indent=2));return
 rows,raw,verdict=construct_candidates();p=popularity();assert collections.Counter(x['property_id'] for x in p)['P17']+sum(x['property_id'] in ('P27','P495') for x in p)==200
 summary=analyze_candidates(rows,{str(k):v for k,v in raw.items()});save(O/'source_summary.json',summary);save(O/'label_summary.json',label_summary(rows))
 m=matrix(p);save(O/'spearman_before.json',m);save(O/'spearman_after_excluding_confirmed_bot.json',{**m,'warning':'No confirmed bot_stub; unknown retained, not proof of no bot effect'})
 keys=m['keys'];save(O/'spearman_delta.json',{'rho':{x:{y:None for y in keys} for x in keys},'reason':'all bot_stub unknown; effect not identifiable'})
 types={}
 for typ in sorted({x['subject_type'] for x in p}):
  q={x['subject_qid'] for x in p if x['subject_type']==typ}; types[typ]={'entities':len(q),'true':0,'false_verified':0,'unknown':len(q),'rate_true_among_decided':None}
 save(O/'bot_stub_summary.json',types)
 stats={'candidate_unique_fact_id':len(rows),'labels':dict(collections.Counter(x['label'] for x in rows)),'source_fact_attributions':sum(len(x['source_ids']) for x in rows),'same_id_cross_source_duplicates':sum(len(x['source_ids'])-1 for x in rows),'cross_source_semantic_dedup':'incomplete','source1_before_9_confirmed_dedup':json.loads((R/'prompt07b_20261209/manifest.json').read_text(encoding='utf8'))['n_original'],'verdicts':dict(collections.Counter(v['verdict'] for v in verdict.values())),'popularity_sample':len(p),'p17_p27_p495':sum(x['property_id'] in ('P17','P27','P495') for x in p),'computed_fact_pop_2026':sum(x['fact_pop_2026'] is not None for x in p),'metrics_coverage':{k:sum(x[k] is not None for x in p) for k in ['fact_pop_near_T1','fact_pop_2026','vi_views_2024','vi_inlinks','sitelinks_T1','enwiki_views_2024']},'bot_stub_unknown':len(p)};save(O/'statistics.json',stats);print(json.dumps({'statistics':stats,'sources':summary},ensure_ascii=False,indent=2))
if __name__=='__main__':main()