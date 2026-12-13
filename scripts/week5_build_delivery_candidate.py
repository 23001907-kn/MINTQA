import pathlib,json,shutil
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2');O=pathlib.Path('data/week5/runs/week5_delivery_20261213');O.mkdir(exist_ok=False)
fields=['fact_id','source_id','domain','relation','label','subject','subject_qid','object','object_qid','old_value','effective_date','passed_date','doc_url','intermediate_values','quote','access_date','label_source','in_sample','check_result','fail_reason']
seen=set();count=0;excluded=[]
with (P/'working_candidate_facts.jsonl').open(encoding='utf8') as f,(O/'candidate_facts_20_fields.jsonl').open('x',encoding='utf8',newline='\n') as w:
 for line in f:
  r=json.loads(line)
  if (r.get('source_correction') or {}).get('candidate_inclusion')=='EXCLUDE_PENDING_REVIEW':excluded.append(r['fact_id']);continue
  if r['fact_id'] in seen:raise ValueError('duplicate id '+r['fact_id'])
  seen.add(r['fact_id']);out={k:r.get(k) for k in fields};out['in_sample']=False
  if out['check_result'] not in ('PASS','FAIL','UNVERIFIED'):out['check_result']='UNVERIFIED'
  assert out['label'] in ('New','Updated','KG-new') and out['source_id'] and out['subject'] and out['relation'] and out['object']
  w.write(json.dumps(out,ensure_ascii=False)+'\n');count+=1
assert count==11914 and excluded==['S1-1679-003-parent']
shutil.copyfile('data/week5/runs/week5_completion_20261213/popularity_results.jsonl',O/'popularity_results.jsonl')
print('candidates',count,'excluded',excluded,'popularity reused')