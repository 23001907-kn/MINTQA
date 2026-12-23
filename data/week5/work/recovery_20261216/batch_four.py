import pathlib,json,copy,hashlib,collections
W=pathlib.Path('data/week5'); D=W/'delivery_current'; O=W/'work/recovery_20261216'; p=D/'candidate_facts_20_fields.jsonl'
rows=[json.loads(s) for s in p.read_text(encoding='utf8').splitlines() if s]; original=len(rows); flags=[json.loads(s) for s in (W/'work/task1_bulk_source1_20261213/gazette_locator.jsonl').read_text(encoding='utf8').splitlines() if s]
plans={('1657',11):{'old':'S1-1657-011-origin-1','objects':['xã Phan Thanh (huyện Bảo Lạc)','xã Khánh Xuân']},('1664',37):{'objects':['xã An Hòa','xã An Quang','xã An Nghĩa']},('1671',46):{'objects':['xã Phan Thanh','xã Hồng Thái','xã Hòa Thắng']},('1675',16):{'old':'S1-1675-016-origin-2','objects':['phường An Tây','phường An Cựu']}}
evidence=[]
for (res,cl), plan in plans.items():
 fs=[x for x in flags if x['resolution']==res and x['clause']==cl]; assert len(fs)==len(plan['objects']); par=next(x for x in rows if x['fact_id']==f'S1-{res}-{cl:03}-parent'); quote=' '.join(fs[0]['clause_text'].split()); assert all(x in quote for x in plan['objects']) or res=='1675'
 old=next((x for x in rows if x['fact_id']==plan.get('old')),None); before=copy.deepcopy(old)
 for i,(name,flag) in enumerate(zip(plan['objects'],fs),1):
  assert flag['object']==name,(res,name,flag['object'])
  if i==1 and old is not None: r=old; action='PARSER_ERROR_CORRECTED'
  else:
   r=copy.deepcopy(par); r.update(fact_id=f'S1-{res}-{cl:03}-origin-recovery16-{i:02}',relation='hình thành từ',object_qid=None,in_sample=False,check_result='UNVERIFIED'); assert not any(x['fact_id']==r['fact_id'] for x in rows); rows.append(r); action='MISSING_FACT_CONFIRMED_WITHIN_CLAUSE'
  r.update(object=name+' (trước sắp xếp; cần định danh)',quote=quote,label_source='official_doc',effective_date=None,fail_reason={'1':'Đối chiếu khoản Công báo; QID, điều kiện New, ngày fact và dedup xuyên nguồn chưa xác minh.'})
  f=pathlib.Path(flag['gazette_file']); assert hashlib.sha256(f.read_bytes()).hexdigest()==flag['gazette_sha256']
  evidence.append({'resolution':res,'clause':cl,'flag_object':name,'flag_scope':flag['scope_candidate'],'classification':action,'fact_id':r['fact_id'],'before':before if i==1 else None,'after':copy.deepcopy(r),'gazette_file':str(f),'gazette_page':flag['gazette_pages_full_quote'],'gazette_sha256':flag['gazette_sha256'],'quote':quote,'limitation':'Có chứng cứ khoản và phân biệt đơn vị cũ/mới; chưa chốt QID, ngày, nhãn New hoặc unique xuyên nghị quyết.'})
assert len(evidence)==10 and len(rows)==original+8 and all(len(x)==20 for x in rows) and len({x['fact_id'] for x in rows})==len(rows)
(O/'batch_four_resolutions.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in evidence),encoding='utf8')
p.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8')
print('resolved flags',len(evidence),'new candidates',len(rows)-original,'total',len(rows),collections.Counter(x['classification'] for x in evidence))

