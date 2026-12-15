import datetime,json,pathlib,sys
sys.path.insert(0,str(pathlib.Path.cwd()))
from src.vi_upd_pivot import evaluate
P=pathlib.Path('data/week5/runs/priority_pivot_20261211')
f=P/'label_validation_results.jsonl';rows=[json.loads(x) for x in f.open(encoding='utf8')]
for r in rows:
 prior=r['prior_conditions_and_evidence'];claims={}
 for k in ['C1','C4','C5']:
  z=prior.get(k,{})
  claims[k]={'status':z.get('status','UNVERIFIED'),'evidence':z.get('evidence')}
 for k in ['C2','C3']:claims[k]={'status':'UNVERIFIED','evidence':None,'reason':'Pivot conditions differ from old scheme; assess independent evidence.'}
 rec={**r,'conditions':claims};out=evaluate(rec);r['condition_claims']=claims;r['conditions']=out['conditions'];r['verdict']=out['verdict'];r['reasons']=out['reasons']
with f.open('w',encoding='utf8') as h:
 for x in rows:h.write(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n')
q=P/'manual_review_queue.jsonl'
with q.open('w',encoding='utf8') as h:
 for r in rows:
  z={'fact_id':r['fact_id'],'source_id':r['source_id'],'conditions':r['conditions'],'condition_evidence':r['condition_claims'],'verdict':r['verdict'],'next_evidence':r['next_evidence'],'reviewer_1':None,'reviewer_2':None,'independent_decisions':None}
  h.write(json.dumps(z,ensure_ascii=False)+'\n')
o=P/'targeted_evidence.json';obs=json.loads(o.read_text(encoding='utf8'))
for x in obs:x['retrieval_method']='web search result, original article URL; raw page not archived';x['review_status']='observation; endpoint and identity require independent review'
o.write_text(json.dumps(obs,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('sample',len(rows),'unverified',sum(x['verdict']=='UNVERIFIED' for x in rows))