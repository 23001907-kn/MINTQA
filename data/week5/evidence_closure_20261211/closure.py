import collections,hashlib,json,pathlib,re
P=pathlib.Path(__file__).resolve().parent
R=pathlib.Path('data/week5'); PREV=R/'final_three_tasks_20261211'
def load(p):
 with p.open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def save(n,x):(P/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def savel(n,x):
 with (P/n).open('w',encoding='utf8') as f:
  for a in x:f.write(json.dumps(a,ensure_ascii=False)+'\n')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def main():
 facts=load(P/'candidate_facts.jsonl'); reviews=load(P/'sample_reviews.jsonl'); byid={x['fact_id']:x for x in facts}
 old={x['fact_id']:x for x in load(R/'recovery_20261211/candidate_facts.jsonl')}
 s2=[x for x in facts if '2' in x['source_ids'] and x['label']=='New']; assert len(s2)==52
 savel('source2_52_date_review.jsonl',[{'fact_id':x['fact_id'],'subject':x['subject'],'relation':x['relation'],'object':x['object'],'old_date_recovery':old[x['fact_id']].get('effective_date'),'current_date':x.get('effective_date'),'proposed_date':None,'legal_effective_date':'2025-06-12','operation_date':'2025-07-01','legal_basis':'https://baochinhphu.vn/nghi-quyet-cua-quoc-hoi-ve-sap-xep-don-vi-hanh-chinh-cap-tinh-102250612191145158.htm','decision':'UNRESOLVED','reason':'Ngày hiệu lực văn bản không tự chứng minh ngày quy ước cho quan hệ; cần xác minh từng khoản và ngữ nghĩa hình thành.'} for x in s2])
 def urls(v):
  if isinstance(v,dict):
   for w in v.values():yield from urls(w)
  elif isinstance(v,list):
   for w in v:yield from urls(w)
  elif isinstance(v,str) and v.startswith(('http://','https://')):yield v
 details=[]
 for x in reviews:
  c=x['conditions']; missing=[{'condition':k,'status':c[k]['status'],'evidence':c[k].get('evidence'),'next_action':x.get('next_actions',{}).get(k)} for k in ('C1','C2','C3','C4','C5') if c[k]['status'] not in ('PASS','N/A')]
  details.append({'fact_id':x['fact_id'],'source_id':x['source_id'],**{k:c[k] for k in ('C1','C2','C3','C4','C5')},'evidence_urls':sorted(set(urls(x))),'missing_evidence':missing,'verdict':x['verdict'],'review_scope':'Kế thừa hồ sơ trước; chưa khẳng định kiểm tra độc lập lại mọi bằng chứng.'})
 assert len(details)==77;savel('sample_evidence_detail.jsonl',details)
 groups=json.loads((R/'final_review_20261211/source1_relation_date_groups.json').read_text(encoding='utf8')); resolution=[]
 for num in sorted({x['resolution'] for x in groups}):
  ids={i for g in groups if g['resolution']==num for i in g['fact_ids']};rows=[byid[i] for i in ids];rel=collections.Counter(x['relation'] for x in rows)
  path=R/'source1'/f'{num}.txt';txt=path.read_text(encoding='utf8') if path.exists() else ''
  mentions=[m.group(0) for m in re.finditer(r'.{0,100}(?:không thực hiện sắp xếp|không sắp xếp|giữ nguyên).{0,180}',txt,flags=re.I)]
  resolution.append({'resolution':num,'candidate_fact_ids':len(ids),'relation_counts':dict(rel),'new_entity_names_observed':len({x['subject'] for x in rows if x['relation']=='thuộc cấp tỉnh'}),'new_entity_count_caveat':'Chuỗi tên ứng viên; chưa chứng minh identity hoặc đầy đủ','unchanged_mentions':mentions,'unchanged_updated_confirmed':0,'unchanged_updated_coverage':'NOT_ENUMERATED','document_text':str(path),'signed_pdf':str(R/'runs/prompt02a_20261208/signed_resolutions'/f'{num}.pdf'),'effective_relation_date':'UNVERIFIED','note':'Nhóm theo mã ID; chưa xác minh từng fact.'})
 assert len(resolution)==34;save('source1_resolutions_coverage.json',resolution)
 offices=load(R/'runs/prompt03c2_20261208/leadership_review.jsonl'); minis=load(R/'runs/prompt05b_20261209/inventory.jsonl');savel('province_office_coverage.jsonl',offices);savel('ministry_office_coverage.jsonl',minis)
 coverage=json.loads((PREV/'source_coverage.json').read_text(encoding='utf8'))
 for x in coverage:
  sid=x['source_id'];x.update(complete_claim=False,unique_source_fact_ids=sum(sid in y['source_ids'] for y in facts),review_rows=sum(y['source_id']==sid for y in reviews),review_verdicts=dict(collections.Counter(y['verdict'] for y in reviews if y['source_id']==sid)))
 save('coverage_matrix.json',coverage);bounds=[]
 for sid in map(str,range(1,8)):
  rows=[x for x in reviews if x['source_id']==sid];v=collections.Counter(x['verdict'] for x in rows);n=len(rows)
  bounds.append({'source_id':sid,'N':sum(sid in x['source_ids'] for x in facts),'n':n,'PASS':v['PASS'],'FAIL':v['FAIL'],'UNVERIFIED':v['UNVERIFIED'],'sample_pass_fraction_bounds':[v['PASS']/n,(v['PASS']+v['UNVERIFIED'])/n] if n else None,'meaning':'Giới hạn logic chỉ trên mẫu; không phải khoảng tin cậy hoặc giới hạn tổng thể.'})
 save('sample_bounds.json',bounds)
 pop=load(P/'popularity_results.jsonl');audit={'count':len(pop),'sample_hash':sha(R/'runs/prompt11a_20261209/sample.jsonl'),'vi_views_12_months_true':sum(x.get('vi_views_12_months') is True for x in pop),'vi_views_value_without_12_months':sum(x.get('vi_views_2024') is not None and x.get('vi_views_12_months') is not True for x in pop),'qid_page_mapping_independently_verified':'NOT_ESTABLISHED','redirect_coverage':'Một title cache; đổi tên/redirect lịch sử chưa bảo đảm đầy đủ','inlinks_measure_dates':dict(collections.Counter(str(x.get('vi_inlinks_measured_date')) for x in pop)),'bot_subject_counts':dict(collections.Counter(x['bot_stub'] for x in {r['subject_qid']:r for r in pop}.values())),'snapshot_T1':'Chưa có corpus đầy đủ','official_export_directory':'https://dumps.wikimedia.org/other/mediawiki_content_current/viwiki/ chỉ hiển thị 2026-08 đến 2026-11 khi kiểm tra; không suy ra mọi kho lưu trữ đều không có','history_caveat':'Cần đủ segment, checksum, cutoff và identity trang; chưa tái dựng.'};save('popularity_cache_audit.json',audit)
 print(json.dumps({'resolutions':len(resolution),'source2_dates':len(s2),'reviews':len(reviews),'province_offices':len(offices),'ministry_slots':len(minis),'popularity':audit},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
