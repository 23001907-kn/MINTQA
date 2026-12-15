import pathlib,json,os,collections,hashlib
P=pathlib.Path('data/week5/runs/week5_final_sync_20261212')
OLD=pathlib.Path('data/week5/runs/week5_completion_20261212')
def readl(p):
 with p.open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def atomic(n,rows):
 tmp=P/(n+'.tmp')
 with tmp.open('w',encoding='utf8',newline='\n') as f:
  for x in rows:f.write(json.dumps(x,ensure_ascii=False)+'\n')
  f.flush();os.fsync(f.fileno())
 os.replace(tmp,P/n)
def main():
 facts=readl(OLD/'candidate_facts.jsonl');reviews=readl(P/'sample_reviews_updated.jsonl');assert len(reviews)==77
 byid={x['fact_id']:x for x in facts}; assert len(byid)==len(facts)==11720
 for r in reviews:
  f=byid[r['fact_id']];sid=r['source_id']; assert sid in f['source_ids']
  old=f.setdefault('checks_by_source',{}).get(sid,{})
  record=dict(old);record.update({'fact_id':r['fact_id'],'source_id':sid,'verdict':r['verdict'],'conditions':{k:v['status'] for k,v in r['conditions'].items()},'condition_evidence':{k:v.get('evidence') for k,v in r['conditions'].items()},'evidence_urls':r.get('evidence_urls',[]),'resolution_run':r.get('resolution_run',{}),'verification_evidence_file':str(P/'sample_reviews_updated.jsonl')})
  f['checks_by_source'][sid]=record;f['in_sample']=True
 for f in facts:
  verdicts=[x.get('verdict') for x in f.get('checks_by_source',{}).values()]
  if 'PASS' in verdicts: f['check_result']='PASS'
  elif 'FAIL' in verdicts and 'UNVERIFIED' not in verdicts:f['check_result']='FAIL'
  elif 'UNVERIFIED' in verdicts:f['check_result']='UNVERIFIED'
 assert collections.Counter(r['verdict'] for r in reviews)=={'PASS':3,'UNVERIFIED':74}
 assert {r['fact_id'] for r in reviews if r['verdict']=='PASS'}=={'S6-B-VLEAGUE1-202425-CHAMPION','S2-03A-UPD-QUANGNINH-CHUTICH','S7-09B-F1-JPN2025-VENUE'}
 atomic('candidate_facts.jsonl',facts)
 fields='fact_id source_id domain relation label subject subject_qid object object_qid old_value effective_date passed_date doc_url intermediate_values quote access_date label_source in_sample check_result fail_reason'.split()
 atomic('candidate_facts_20_fields.jsonl',[{k:x.get(k) for k in fields} for x in facts])
 print(json.dumps({'sample':len(reviews),'verdicts':dict(collections.Counter(r['verdict'] for r in reviews)),'total':len(facts),'updated_ids':sum(x['label']=='Updated' and x['check_result']=='PASS' for x in facts)},ensure_ascii=False))
if __name__=='__main__':main()
