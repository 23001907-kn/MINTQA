import collections,json,pathlib,sys
P=pathlib.Path('data/week5/final_three_tasks_20261211');sys.path.insert(0,str(P))
from base_summary import wilson
rows=[json.loads(x) for x in (P/'sample_reviews.jsonl').open(encoding='utf8')];summary=json.loads((P/'summary.json').read_text(encoding='utf8'));out=[]
for sid in map(str,range(1,8)):
 rr=[x for x in rows if x['source_id']==sid];c=collections.Counter(x['verdict'] for x in rr);n=len(rr);dec=c['PASS']+c['FAIL'];N=sum(x['unique_source_fact_ids'] for x in summary['rows'] if x['source_id']==sid);complete=bool(n and not c['UNVERIFIED'])
 out.append({'source_id':sid,'universe_N':N,'sample_size':n,'PASS':c['PASS'],'FAIL':c['FAIL'],'UNVERIFIED':c['UNVERIFIED'],'decided':dec,'pass_fraction':c['PASS']/n if complete else None,'wilson95':wilson(c['PASS'],n) if complete else None,'projected_valid_facts':N*c['PASS']/n if complete else None,'descriptive_bounds':[c['PASS']/n,(c['PASS']+c['UNVERIFIED'])/n] if n else None,'reason':'unresolved random-sample items prevent representative Wilson or projected yield' if c['UNVERIFIED'] else None})
(P/'sample_statistics.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print([(x['source_id'],x['sample_size'],x['PASS'],x['UNVERIFIED'],x['wilson95']) for x in out])