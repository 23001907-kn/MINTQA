"""Reconcile five NQ 1687 clauses against cached official gazette and current candidate set."""
import json,pathlib,copy,hashlib,re,unicodedata
W=pathlib.Path('data/week5');O=W/'work/continuation_20261216';P=W/'delivery_current/candidate_facts_20_fields.jsonl'
rows=[json.loads(x) for x in P.read_text(encoding='utf8').splitlines()]; flags=[json.loads(x) for x in (W/'work/task1_bulk_source1_20261213/gazette_locator.jsonl').read_text(encoding='utf8').splitlines()]
expected={14:[('xã Hiếu Nhơn','whole'),('xã Hiếu Nghĩa','whole'),('xã Hiếu Thành','whole')],17:[('xã Nhơn Bình','whole'),('xã Trà Côn','whole'),('xã Tân Mỹ','whole'),('thị trấn Tam Bình','partial')],21:[('xã Mỹ Thạnh Trung','whole'),('thị trấn Tam Bình','remainder')],22:[('xã Loan Mỹ','whole'),('xã Bình Ninh','whole'),('xã Ngãi Tứ','partial'),('thị trấn Trà Ôn','remainder')],30:[('xã An Trường A','whole'),('xã An Trường','whole')],48:[('xã Trường Thọ','whole'),('xã Nhị Trường','whole')],65:[('xã Phú Sơn','whole'),('xã Tân Thiềng','whole'),('xã Vĩnh Thành','whole')],92:[('xã Mỹ Thạnh (huyện Giồng Trôm)','whole'),('xã Thuận Điền','whole'),('xã Lương Phú','whole')],94:[('xã Lương Hòa (huyện Giồng Trôm)','whole'),('xã Phong Nẫm','whole')],95:[('xã Thừa Đức','whole'),('xã Thới Thuận','whole')],100:[('xã Thới Lai','whole'),('xã Châu Hưng','whole')]}

def norm(s):return ' '.join(unicodedata.normalize('NFC',re.sub(r'\s*\([^)]*\)','',s or '')).casefold().split())
evidence=[]
for cl,expect in expected.items():
 fs=[x for x in flags if x['resolution']=='1687' and x['clause']==cl];assert [(x['object'],x['scope_candidate']) for x in fs]==expect
 parent=next(r for r in rows if r['fact_id']==f'S1-1687-{cl:03}-parent')
 for i,f in enumerate(fs,1):
  assert f['gazette_pages_full_quote'] and f['subject_literal_in_clause'] and f['object_name_literal_in_clause']
  pdf=pathlib.Path(f['gazette_file']);assert hashlib.sha256(pdf.read_bytes()).hexdigest()==f['gazette_sha256']
  matches=[r['fact_id'] for r in rows if r['source_id']=='1' and r['relation']=='hình thành từ' and r['subject'].casefold()==parent['subject'].casefold() and norm(r['object'])==norm(f['object'])];assert not matches,matches
  r=copy.deepcopy(parent);r.update(fact_id=f'S1-1687-{cl:03}-origin-cont16-{i:02}',relation='hình thành từ',object=f['object']+' (trước sắp xếp; cần định danh)',object_qid=None,effective_date=None,quote=' '.join(f['clause_text'].split()),in_sample=False,check_result='UNVERIFIED',fail_reason={'1':'Đối chiếu Công báo theo khoản; danh tính, QID, điều kiện New, ngày fact và dedup ngữ nghĩa xuyên nguồn chưa xác minh.'});rows.append(r)
  evidence.append({'resolution':'1687/NQ-UBTVQH15','clause':cl,'classification':'MISSING_CANDIDATE_ADDED_WITHIN_CLAUSE','fact_id':r['fact_id'],'object':f['object'],'scope':f['scope_candidate'],'gazette_file':str(pdf),'gazette_sha256':f['gazette_sha256'],'gazette_pages':f['gazette_pages_full_quote'],'quote':r['quote'],'dedup_limit':'No exact normalized subject/object pair in preexisting source 1; identity and cross-source semantic dedup remain unresolved.'})
assert len(evidence)==29 and all(len(r)==20 for r in rows) and len({r['fact_id'] for r in rows})==len(rows)
(O/'nq1687_eleven_clauses.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in evidence),encoding='utf8')
P.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf8')
print('new candidates',len(evidence),'total',len(rows))
