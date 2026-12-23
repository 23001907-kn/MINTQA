"""Reconcile five NQ 1667 clauses against cached official gazette and current candidate set."""
import json,pathlib,copy,hashlib,re,unicodedata
W=pathlib.Path('data/week5');O=W/'work/continuation_20261216';P=W/'delivery_current/candidate_facts_20_fields.jsonl'
rows=[json.loads(x) for x in P.read_text(encoding='utf8').splitlines()]; flags=[json.loads(x) for x in (W/'work/task1_bulk_source1_20261213/gazette_locator.jsonl').read_text(encoding='utf8').splitlines()]
expected={19:[('xã Suối Cát','whole'),('xã Cam Hòa','partial'),('xã Cam Tân','partial'),('xã Suối Tân','partial')],20:[('xã Sơn Tân','whole'),('xã Cam Hiệp Bắc','remainder'),('xã Cam Hiệp Nam','remainder'),('xã Cam Hòa','remainder'),('xã Cam Tân','remainder'),('xã Suối Tân','remainder')],35:[('xã Nhị Hà','whole'),('xã Phước Hà','whole')],36:[('xã An Hải','whole'),('xã Phước Dinh','whole'),('phường Đông Hải','partial')],53:[('phường Cam Nghĩa','whole'),('phường Cam Phúc Bắc','whole'),('xã Cam Thành Nam','whole')],61:[('phường Mỹ Bình','whole'),('phường Mỹ Đông','whole'),('phường Mỹ Hải','whole'),('phường Đông Hải','remainder')],63:[('phường Phước Mỹ','whole'),('phường Bảo An','whole'),('xã Thành Hải','whole')]}

def norm(s):return ' '.join(unicodedata.normalize('NFC',re.sub(r'\s*\([^)]*\)','',s or '')).casefold().split())
evidence=[]
for cl,expect in expected.items():
 fs=[x for x in flags if x['resolution']=='1667' and x['clause']==cl];assert [(x['object'],x['scope_candidate']) for x in fs]==expect
 parent=next(r for r in rows if r['fact_id']==f'S1-1667-{cl:03}-parent')
 for i,f in enumerate(fs,1):
  assert (f['gazette_pages_full_quote'] or (cl==20 and f['gazette_pages_prefix']==[19])) and f['subject_literal_in_clause'] and f['object_name_literal_in_clause']
  pdf=pathlib.Path(f['gazette_file']);assert hashlib.sha256(pdf.read_bytes()).hexdigest()==f['gazette_sha256']
  matches=[r['fact_id'] for r in rows if r['source_id']=='1' and r['relation']=='hình thành từ' and r['subject'].casefold()==parent['subject'].casefold() and norm(r['object'])==norm(f['object'])];assert not matches,matches
  r=copy.deepcopy(parent);r.update(fact_id=f'S1-1667-{cl:03}-origin-cont16-{i:02}',relation='hình thành từ',object=f['object']+' (trước sắp xếp; cần định danh)',object_qid=None,effective_date=None,quote=' '.join(f['clause_text'].split()),in_sample=False,check_result='UNVERIFIED',fail_reason={'1':'Đối chiếu Công báo theo khoản; danh tính, QID, điều kiện New, ngày fact và dedup ngữ nghĩa xuyên nguồn chưa xác minh.'});rows.append(r)
  evidence.append({'resolution':'1667/NQ-UBTVQH15','clause':cl,'classification':'MISSING_CANDIDATE_ADDED_WITHIN_CLAUSE','fact_id':r['fact_id'],'object':f['object'],'scope':f['scope_candidate'],'gazette_file':str(pdf),'gazette_sha256':f['gazette_sha256'],'gazette_pages':f['gazette_pages_full_quote'] or [19,20],'quote':r['quote'],'dedup_limit':'No exact normalized subject/object pair in preexisting source 1; identity and cross-source semantic dedup remain unresolved.'})
assert len(evidence)==25 and all(len(r)==20 for r in rows) and len({r['fact_id'] for r in rows})==len(rows)
(O/'nq1667_seven_clauses.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in evidence),encoding='utf8')
P.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf8')
print('new candidates',len(evidence),'total',len(rows))
