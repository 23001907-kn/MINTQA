"""Reconcile five NQ 1680 clauses against cached official gazette and current candidate set."""
import json,pathlib,copy,hashlib,re,unicodedata
W=pathlib.Path('data/week5');O=W/'work/continuation_20261216';P=W/'delivery_current/candidate_facts_20_fields.jsonl'
rows=[json.loads(x) for x in P.read_text(encoding='utf8').splitlines()]; flags=[json.loads(x) for x in (W/'work/task1_bulk_source1_20261213/gazette_locator.jsonl').read_text(encoding='utf8').splitlines()]
expected={7:[('xã Lâm Hóa','whole'),('xã Thanh Hóa','whole')],8:[('xã Thanh Thạch','whole'),('xã Hương Hóa','whole')],50:[('xã Triệu Nguyên','whole'),('xã Ba Lòng','whole')],56:[('xã Tân Thành (huyện Hướng Hóa)','whole'),('xã Tân Long','whole'),('thị trấn Lao Bảo','whole')],66:[('xã Hải Phú (huyện Hải Lăng)','whole'),('xã Hải Lâm','whole'),('xã Hải Thượng','whole')],74:[('phường 1','whole'),('phường 3 (thành phố Đông Hà)','whole'),('phường 4','whole'),('phường Đông Giang','whole'),('phường Đông Thanh','whole')],75:[('phường 2 (thành phố Đông Hà)','whole'),('phường 5','whole'),('phường Đông Lễ','whole'),('phường Đông Lương','whole')],76:[('phường 1','whole'),('phường 2','whole'),('phường 3 (thị xã Quảng Trị)','whole'),('phường An Đôn','whole'),('xã Hải Lệ','whole')]}

def norm(s):return ' '.join(unicodedata.normalize('NFC',re.sub(r'\s*\([^)]*\)','',s or '')).casefold().split())
evidence=[]
for cl,expect in expected.items():
 fs=[x for x in flags if x['resolution']=='1680' and x['clause']==cl];assert [(x['object'],x['scope_candidate']) for x in fs]==expect
 parent=next(r for r in rows if r['fact_id']==f'S1-1680-{cl:03}-parent')
 for i,f in enumerate(fs,1):
  assert f['gazette_pages_full_quote'] and f['subject_literal_in_clause'] and f['object_name_literal_in_clause']
  pdf=pathlib.Path(f['gazette_file']);assert hashlib.sha256(pdf.read_bytes()).hexdigest()==f['gazette_sha256']
  matches=[r['fact_id'] for r in rows if r['source_id']=='1' and r['relation']=='hình thành từ' and r['subject'].casefold()==parent['subject'].casefold() and norm(r['object'])==norm(f['object'])];assert not matches,matches
  r=copy.deepcopy(parent);r.update(fact_id=f'S1-1680-{cl:03}-origin-cont16-{i:02}',relation='hình thành từ',object=f['object']+' (trước sắp xếp; cần định danh)',object_qid=None,effective_date=None,quote=' '.join(f['clause_text'].split()),in_sample=False,check_result='UNVERIFIED',fail_reason={'1':'Đối chiếu Công báo theo khoản; danh tính, QID, điều kiện New, ngày fact và dedup ngữ nghĩa xuyên nguồn chưa xác minh.'});rows.append(r)
  evidence.append({'resolution':'1680/NQ-UBTVQH15','clause':cl,'classification':'MISSING_CANDIDATE_ADDED_WITHIN_CLAUSE','fact_id':r['fact_id'],'object':f['object'],'scope':f['scope_candidate'],'gazette_file':str(pdf),'gazette_sha256':f['gazette_sha256'],'gazette_pages':f['gazette_pages_full_quote'],'quote':r['quote'],'dedup_limit':'No exact normalized subject/object pair in preexisting source 1; identity and cross-source semantic dedup remain unresolved.'})
assert len(evidence)==26 and all(len(r)==20 for r in rows) and len({r['fact_id'] for r in rows})==len(rows)
(O/'nq1680_eight_clauses.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in evidence),encoding='utf8')
P.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf8')
print('new candidates',len(evidence),'total',len(rows))
