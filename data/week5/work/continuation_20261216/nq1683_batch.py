"""Reconcile five NQ 1683 clauses against cached official gazette and current candidate set."""
import json,pathlib,copy,hashlib,re,unicodedata
W=pathlib.Path('data/week5');O=W/'work/continuation_20261216';P=W/'delivery_current/candidate_facts_20_fields.jsonl'
rows=[json.loads(x) for x in P.read_text(encoding='utf8').splitlines()]; flags=[json.loads(x) for x in (W/'work/task1_bulk_source1_20261213/gazette_locator.jsonl').read_text(encoding='utf8').splitlines()]
expected={39:[('xã Hà Châu','whole'),('xã Nga My','whole'),('xã Điềm Thụy','whole'),('xã Thượng Đình','remainder')],76:[('phường Trưng Vương','whole'),('phường Túc Duyên','whole'),('phường Đồng Quang','whole'),('phường Quang Trung','whole'),('phường Hoàng Văn Thụ','whole'),('phường Tân Thịnh','whole'),('phường Phan Đình Phùng','whole'),('phường Gia Sàng','partial')],79:[('phường Hương Sơn','whole'),('xã Đồng Liên','whole'),('phường Gia Sàng','remainder'),('phường Cam Giá','remainder')],87:[('phường Trung Thành (thành phố Phổ Yên)','whole'),('phường Đông Cao','whole'),('phường Tân Phú','whole'),('phường Thuận Thành','whole')]}

def norm(s):return ' '.join(unicodedata.normalize('NFC',re.sub(r'\s*\([^)]*\)','',s or '')).casefold().split())
evidence=[]
for cl,expect in expected.items():
 fs=[x for x in flags if x['resolution']=='1683' and x['clause']==cl];assert [(x['object'],x['scope_candidate']) for x in fs]==expect
 parent=next(r for r in rows if r['fact_id']==f'S1-1683-{cl:03}-parent')
 for i,f in enumerate(fs,1):
  assert f['gazette_pages_full_quote'] and f['subject_literal_in_clause'] and f['object_name_literal_in_clause']
  pdf=pathlib.Path(f['gazette_file']);assert hashlib.sha256(pdf.read_bytes()).hexdigest()==f['gazette_sha256']
  matches=[r['fact_id'] for r in rows if r['source_id']=='1' and r['relation']=='hình thành từ' and r['subject'].casefold()==parent['subject'].casefold() and norm(r['object'])==norm(f['object'])];assert not matches,matches
  r=copy.deepcopy(parent);r.update(fact_id=f'S1-1683-{cl:03}-origin-cont16-{i:02}',relation='hình thành từ',object=f['object']+' (trước sắp xếp; cần định danh)',object_qid=None,effective_date=None,quote=' '.join(f['clause_text'].split()),in_sample=False,check_result='UNVERIFIED',fail_reason={'1':'Đối chiếu Công báo theo khoản; danh tính, QID, điều kiện New, ngày fact và dedup ngữ nghĩa xuyên nguồn chưa xác minh.'});rows.append(r)
  evidence.append({'resolution':'1683/NQ-UBTVQH15','clause':cl,'classification':'MISSING_CANDIDATE_ADDED_WITHIN_CLAUSE','fact_id':r['fact_id'],'object':f['object'],'scope':f['scope_candidate'],'gazette_file':str(pdf),'gazette_sha256':f['gazette_sha256'],'gazette_pages':f['gazette_pages_full_quote'],'quote':r['quote'],'dedup_limit':'No exact normalized subject/object pair in preexisting source 1; identity and cross-source semantic dedup remain unresolved.'})
assert len(evidence)==20 and all(len(r)==20 for r in rows) and len({r['fact_id'] for r in rows})==len(rows)
(O/'nq1683_four_clauses.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in evidence),encoding='utf8')
P.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf8')
print('new candidates',len(evidence),'total',len(rows))
