import argparse,collections,csv,datetime,json,math,pathlib,re,subprocess,sys
P=pathlib.Path(__file__).resolve().parent
ROOT=pathlib.Path('data/week5'); R=ROOT/'runs'
U={1:R/'prompt07a_20261209/universe_1.jsonl',**{i:R/f'prompt07a_20261209/universe_{i}.jsonl' for i in range(2,6)},**{i:R/f'prompt10a_20261209/universe_{i}.jsonl' for i in (6,7)}}
def read(p):
 with pathlib.Path(p).open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def wilson(p,n):
 if not n:return None
 z=1.959963984540054;rate=p/n;den=1+z*z/n;mid=(rate+z*z/(2*n))/den;d=z*math.sqrt(rate*(1-rate)/n+z*z/(4*n*n))/den
 return [mid-d,mid+d]
def compute(facts,raw):
 ids=[x['fact_id'] for x in facts]
 if len(ids)!=len(set(ids)):raise ValueError('candidate fact ID duplicated')
 rawcounts=collections.Counter((str(k),x['fact']['label']) for k,rows in raw.items() for x in rows)
 out=[]
 for sid in map(str,sorted(raw)):
  source_unknown=any(v.get('verdict')=='UNVERIFIED' for f in facts for k,v in f.get('checks_by_source',{}).items() if k==sid)
  for label in ('New','Updated','KG-new'):
   rr=[x for x in facts if sid in x['source_ids'] and x['label']==label]
   if not rr and not rawcounts[sid,label] and label=='KG-new':continue
   vs=[x['checks_by_source'][sid].get('verdict') for x in rr if sid in x['checks_by_source']]
   if any(x not in ('PASS','FAIL','UNVERIFIED') for x in vs):raise ValueError('unknown verdict')
   v=collections.Counter(vs);n=v['PASS']+v['FAIL']; rate=v['PASS']/n if n and not source_unknown else None
   def validqid(v):return bool(re.fullmatch(r'Q[1-9][0-9]*',str(v or '')))
   def day(v):
    try:return len(v)==10 and datetime.date.fromisoformat(v).isoformat()==v
    except (TypeError,ValueError):return False
   out.append({'source_id':sid,'label':label,'raw_available_universe_rows':rawcounts[sid,label],
    'unique_source_fact_ids':len(rr),'qid_both':None,
    'effective_exact_day':sum(day(x.get('effective_date')) for x in rr),'sampled':len(vs),'PASS':v['PASS'],'FAIL':v['FAIL'],'UNVERIFIED':v['UNVERIFIED'],'decided':n,'pass_rate':rate,'wilson95':wilson(v['PASS'],n) if not source_unknown else None,
    'projected_yield':len(rr)*rate if rate is not None else None,'events':None})
 summary={'dedup':'unique by fact_id only; semantic duplicates unresolved','raw_scope':'available source universes; not complete source inventories','qid_scope':'NA: QID identity validation incomplete; syntax count is not verified count','total_unique_fact_ids':len(facts),'source_attributions':sum(len(x['source_ids']) for x in facts),'cross_source_same_id':sum(len(x['source_ids'])-1 for x in facts),'labels':dict(collections.Counter(x['label'] for x in facts)),'sample_verdicts':dict(collections.Counter(v.get('verdict') for x in facts for v in x['checks_by_source'].values())),'rows':out}
 return summary
def display_row(x):
 return f"{x['source_id']:<8} {x['label']:<10} {x['raw_available_universe_rows']:>5}   {x['unique_source_fact_ids']:>6}   {str(x['qid_both'] if x['qid_both'] is not None else 'NA'):>5}   {x['effective_exact_day']:>5}   {x['sampled']:>4}   {x['PASS']:>3}   {x['FAIL']:>3}   {x['UNVERIFIED']:>3}"
def pdf_check(path,summary):
 py="import fitz,sys;print(fitz.open(sys.argv[1])[0].get_text())"
 p=subprocess.run(['python','-c',py,str(path)],capture_output=True,text=True,encoding='utf8')
 if p.returncode:raise RuntimeError('system python with PyMuPDF required: '+p.stderr)
 lines={' '.join(x.split()) for x in p.stdout.splitlines()}
 expected=[' '.join(display_row(r).split()) for r in summary['rows']]
 missing=[r for r in expected if r not in lines]
 return {'pdf':str(path),'rows_expected':len(expected),'rows_matched':len(expected)-len(missing),'missing_rows':missing,'match':not missing,'scope':'all source-label count rows on PDF page 1'}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--candidate',type=pathlib.Path,default=P/'candidate_facts.jsonl');ap.add_argument('--out',type=pathlib.Path,default=P);ap.add_argument('--pdf',type=pathlib.Path);args=ap.parse_args()
 facts=read(args.candidate);raw={i:read(p) for i,p in U.items()};z=compute(facts,raw);args.out.mkdir(exist_ok=True,parents=True)
 (args.out/'summary.json').write_text(json.dumps(z,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 with (args.out/'summary.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(z['rows'][0]));w.writeheader();w.writerows(z['rows'])
 if args.pdf:
  z['pdf_comparison']=pdf_check(args.pdf,z);(args.out/'pdf_comparison.json').write_text(json.dumps(z['pdf_comparison'],ensure_ascii=False,indent=2)+'\n',encoding='utf8')
  if not z['pdf_comparison']['match']:print(json.dumps(z,ensure_ascii=False,indent=2));sys.exit(1)
 print(json.dumps(z,ensure_ascii=False,indent=2))
if __name__=='__main__':main()