import pathlib,json
P=pathlib.Path('data/week5/runs/week5_source_completeness_20261212')
for n in ['candidate_facts.jsonl','candidate_facts_20_fields.jsonl','source1_new_updated.jsonl']:
 p=P/n;t=p.with_suffix('.tmp')
 with p.open(encoding='utf8') as a,t.open('w',encoding='utf8',newline='\n') as b:
  for line in a:
   x=json.loads(line);f=x.get('fact',x)
   if f.get('fact_id','').startswith('S1-1655-034-origin-sourcecheck-'):
    assert 'của xã Đông Hưng' in f['quote'];f['quote']=f['quote'].replace('của xã Đông Hưng','của xã xã Đông Hưng')
   b.write(json.dumps(x,ensure_ascii=False)+'\n')
 t.replace(p)
print('Restored repeated xã xã from signed PDF 1655 khoản 34 in all three views.')
