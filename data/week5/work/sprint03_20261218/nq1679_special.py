import collections, copy, json, pathlib, re, sys
sys.path.insert(0,str(pathlib.Path.cwd()))
from scripts.week5_source1_parser_experimental import norm
W=pathlib.Path('data/week5');D=W/'delivery_current';O=W/'work/sprint03_20261218'
read=lambda p:[json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x]
facts=read(D/'candidate_facts_20_fields.jsonl');ids={x['fact_id'] for x in facts}
gaz={(x['resolution'],x['clause']):x for x in read(W/'work/source1_batch_stage_20261213_v2/gazette_clause_comparison_v3.jsonl')}
sample=next(x for x in facts if x['fact_id']=='S1-1656-055-origin-sprint-17-01')
clauses={7:[('x\u00e3 \u0110\u1ed3ng Rui','whole'),('x\u00e3 H\u1ea3i L\u1ea1ng','partial'),('x\u00e3 H\u1ea3i H\u00f2a','partial_after_boundary_adjustment')],31:[('ph\u01b0\u1eddng C\u1ed9ng H\u00f2a','whole'),('x\u00e3 S\u00f4ng Khoai','whole'),('x\u00e3 Hi\u1ec7p H\u00f2a','whole')],52:[('th\u1ecb tr\u1ea5n C\u00e1i R\u1ed3ng','whole')]+[('x\u00e3 '+x,'whole') for x in ['B\u1ea3n Sen','B\u00ecnh D\u00e2n','\u0110\u00e0i Xuy\u00ean','\u0110o\u00e0n K\u1ebft','\u0110\u00f4ng X\u00e1','H\u1ea1 Long','Minh Ch\u00e2u','Ng\u1ecdc V\u1eebng','Quan L\u1ea1n','Th\u1eafng L\u1ee3i','V\u1ea1n Y\u00ean']],53:[('th\u1ecb tr\u1ea5n C\u00f4 T\u00f4','whole'),('x\u00e3 \u0110\u1ed3ng Ti\u1ebfn','whole'),('x\u00e3 Thanh L\u00e2n','whole')]}
n=lambda s:norm(re.sub(r'\s*\([^)]*\)','',s or '')).casefold()
new=[];evidence=[]
for clause,items in clauses.items():
 parent=next(x for x in facts if x['fact_id']==f'S1-1679-{clause:03}-parent');g=gaz['1679',clause]
 for i,(obj,scope) in enumerate(items,1):
  collisions=[x for x in facts if x['relation']==sample['relation'] and n(x['subject'])==n(parent['subject']) and n(x['object'])==n(obj)]
  if collisions:print('SKIP',clause,obj,[(x['fact_id'],x['subject']) for x in collisions]);continue
  r=copy.deepcopy(sample);r.update(fact_id=f'S1-1679-{clause:03}-origin-sprint03-{i:02}',subject=parent['subject'],object=obj+' (tr\u01b0\u1edbc s\u1eafp x\u1ebfp; c\u1ea7n \u0111\u1ecbnh danh)',doc_url=parent['doc_url'],quote=' '.join(g['official_clause_text'].split()),access_date='2026-12-18');assert r['fact_id'] not in ids and len(r)==20
  new.append(r);evidence.append({'fact_id':r['fact_id'],'resolution':'1679','clause':clause,'object':obj,'scope':scope,'classification':'MISSING_ADDED','quote':g['official_clause_text'],'gazette':g['official_gazette_file'],'gazette_sha256':g['official_gazette_pdf_sha256'],'identity':'UNVERIFIED','note':'Clause 3 adjustment requires separate territory identity review.' if clause==7 and i==3 else 'Entity identity and semantic dedup pending.'})
with (D/'candidate_facts_20_fields.jsonl').open('a',encoding='utf8',newline='\n') as out:
 for x in new:out.write(json.dumps(x,ensure_ascii=False)+'\n')
(O/'nq1679_special_evidence.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in evidence),encoding='utf8')
print('added',len(new),'scopes',collections.Counter(x['scope'] for x in evidence),'total',len(facts)+len(new))
