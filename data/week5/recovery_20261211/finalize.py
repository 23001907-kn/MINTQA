import collections,datetime,hashlib,importlib.util,json,math,pathlib,re
from scipy.stats import spearmanr
P=pathlib.Path('data/week5/recovery_20261211');OLD=pathlib.Path('data/week5/final_delivery')
def load(n):return json.loads((P/n).read_text(encoding='utf8'))
def read(n):
 with (P/n).open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def save(n,x):(P/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def main():
 rows=read('candidate_facts.jsonl');pop=read('popularity_results.jsonl');bot=load('bot_probe.json');lookup={x['qid']:x for x in bot if x.get('bot_stub')=='false'}
 for p in pop:
  b=lookup.get(p['subject_qid'])
  if b:
   p['bot_stub']='false';p['bot_stub_missing_reason']=None;p['missing_reasons'].pop('bot_stub',None);p['bot_stub_evidence']={'file':'bot_probe.json','revision_id':b['revision_id'],'timestamp':b['revision_timestamp'],'conservative_cleaned_length':b['conservative_cleaned_length'],'reason':b['reason']}
 tmp=P/'popularity_results.jsonl.tmp'
 with tmp.open('x',encoding='utf8') as f:
  for p in pop:f.write(json.dumps(p,ensure_ascii=False,sort_keys=True)+'\n')
 tmp.replace(P/'popularity_results.jsonl')
 types={}
 for typ in sorted({p['subject_type'] for p in pop}):
  subset={p['subject_qid']:p for p in pop if p['subject_type']==typ};c=collections.Counter(p['bot_stub'] for p in subset.values());types[typ]={'entities':len(subset),'true':c['true'],'false':c['false'],'unknown':c['unknown'],'rate_true_among_decided':0.0 if c['false'] else None}
 keys=['fact_pop_near_T1','vi_views_2024','vi_inlinks','sitelinks_T1','enwiki_views_2024']
 def matrix(a):
  a=[r for r in a if r['vi_views_12_months']];rho={};n={}
  for x in keys:
   rho[x]={};n[x]={}
   for y in keys:
    pairs=[(z[x],z[y]) for z in a if z[x] is not None and z[y] is not None];n[x][y]=len(pairs);v=None
    if len(pairs)>=3 and len({u for u,vv in pairs})>1 and len({vv for u,vv in pairs})>1:
     v=float(spearmanr([u for u,vv in pairs],[vv for u,vv in pairs]).statistic)
     if not math.isfinite(v):v=None
    rho[x][y]=v
  return {'keys':keys,'rho':rho,'n':n,'n_rows':len(a),'filter':'vi_views complete; pairwise; fact rows; unknown retained'}
 before=matrix(pop);after=matrix([r for r in pop if r['bot_stub']!='true']);save('spearman_before.json',before);save('spearman_after.json',after);save('bot_summary.json',types)
 spec=importlib.util.spec_from_file_location('oldbuild',OLD/'build_delivery.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 labels=m.label_summary(rows);sources=m.analyze_candidates(rows);save('label_summary.json',labels);save('source_summary.json',sources)
 stats={'unique_facts':len(rows),'attributions':sum(len(x['source_ids']) for x in rows),'labels':dict(collections.Counter(x['label'] for x in rows)),'verdicts':dict(collections.Counter(v['verdict'] for r in rows for v in r['checks_by_source'].values())),'sample_fact_count':len(pop),'cap':sum(x['property_id'] in ['P17','P27','P495'] for x in pop),'bot_subjects':dict(collections.Counter({k:sum(v[k] for v in types.values()) for k in ['true','false','unknown']})),'bot_fact_rows':dict(collections.Counter(x['bot_stub'] for x in pop)),'coverage':{k:sum(x[k] is not None for x in pop) for k in ['fact_pop_near_T1','fact_pop_2026','vi_views_2024','vi_inlinks','sitelinks_T1','enwiki_views_2024']}}
 save('statistics.json',stats)
 assert len(rows)==len({x['fact_id'] for x in rows});assert len(pop)==1000 and stats['cap']==200;assert all(x['fact_pop_near_T1'] is None for x in pop);assert all(v['verdict']!='PASS' for r in rows for v in r['checks_by_source'].values());print(json.dumps({'statistics':stats,'source_summary':sources},ensure_ascii=False,indent=2))
if __name__=='__main__':main()