import json,pathlib,re,sys,collections,hashlib
sys.path.insert(0,str(pathlib.Path.cwd()));from scripts.week5_source1_parser_experimental import parse,norm
W=pathlib.Path('data/week5');O=W/'work/final_execution_20261217';read=lambda p:[json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x]
clauses=read(W/'work/closure_20261216/nq1655_clause_comparison.jsonl');facts=read(W/'delivery_current/candidate_facts_20_fields.jsonl');byid={r['fact_id']:r for r in facts}
def n(s):return norm(re.sub(r'\s*\([^)]*\)','',s or '')).casefold()
idx=collections.defaultdict(list)
for r in facts:
 if '1' in str(r['source_id']).split('|') and r['relation']=='hình thành từ':idx[(n(r['subject']),n(r['object']))].append(r)
out=[]
for c in clauses:
 cl=c['clause'];expected=parse(c['quote'])
 if cl==13:expected=[{'object':'xã Đất Mũi','scope':'whole'},{'object':'xã Viên An','scope':'partial'},{'object':'xã Tân Ân','scope':'remainder'}]
 if cl==38:expected=[{'object':'xã Ninh Thạnh Lợi A','scope':'whole'},{'object':'xã Ninh Thạnh Lợi','scope':'whole'}]
 assert expected is not None,(cl,c['quote'])
 parent=byid[f'S1-1655-{cl:03}-parent']; candidates=[r for r in facts if r['source_id']=='1' and r['relation']=='hình thành từ' and r['subject']==parent['subject']]
 for e in expected:
  matched=[r for r in candidates if n(r['object'])==n(e['object'])];assert len(matched)==1,(cl,e,[(r['fact_id'],r['object']) for r in matched]);r=matched[0];collision=idx[(n(r['subject']),n(r['object']))]
  out.append({'fact_id':r['fact_id'],'resolution':'1655/NQ-UBTVQH15','article':1,'clause':cl,'subject_new':parent['subject'],'object_old_as_text':e['object'],'scope':e['scope'],'candidate_object':r['object'],'same_name_pair_ids':[x['fact_id'] for x in collision],'same_name_pair_province_qualified':[{'fact_id':x['fact_id'],'subject':x['subject'],'object':x['object']} for x in collision if x['fact_id']!=r['fact_id']],'classification':'TRIPLE_AND_SCOPE_REVIEWED_IDENTITY_PENDING','identity_reason':'Danh tính địa bàn cũ và trùng liên nghị quyết cần chứng cứ độc lập; không suy đồng nhất theo tên.','gazette':c.get('gazette','congbao_801_802.pdf'),'gazette_sha256':c.get('gazette_sha256','e905c5e690bcf0f2217425d946b6272f3c14ca93170cc4a47e52422427adde69'),'quote':c['quote']})
assert len(out)==185 and len({r['fact_id'] for r in out})==185
(O/'nq1655_185_scope_identity_review.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in out),encoding='utf8')
print('reviewed',len(out),'scope',dict(collections.Counter(x['scope'] for x in out)),'same-name-pair candidates',sum(len(x['same_name_pair_ids'])>1 for x in out))
