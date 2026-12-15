import collections,datetime,hashlib,json,pathlib,sys
ROOT=pathlib.Path.cwd();sys.path.insert(0,str(ROOT))
from src.vi_upd_pivot import evaluate,dedup_by_id
OUT=ROOT/'data/week5/runs/priority_pivot_20261211';R=ROOT/'data/week5/runs';F=ROOT/'data/week5/final_review_20261211'
NOW=datetime.datetime.now(datetime.timezone.utc).isoformat()
def read(p):
 with p.open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def write(n,rows):
 with (OUT/n).open('x',encoding='utf8') as f:
  for x in rows:f.write(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n')
def save(n,x):(OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
spec=(ROOT/'DINH_HUONG_MINTQA_VI.md').read_text(encoding='utf8')
sec=spec.split('## 9. Kiểm chứng định nghĩa nhãn',1)[1].split('## 10.',1)[0]
lines=[x for x in sec.splitlines() if x.startswith('|') and not x.startswith('|---') and not x.startswith('| Kiểm tra')]
checklist=[{'requirement_verbatim':x,'source':'DINH_HUONG_MINTQA_VI.md section 9','status':'NOT_COMPLETED','note':'Research-level validation requires experiment data; Spearman exists only partial with T1 and bot coverage missing.'} for x in lines]
save('section9_checklist.json',{'source_section_text_verbatim':sec,'requirements':checklist,'human_review_section':'DINH_HUONG_MINTQA_VI.md §6.6: 300 stratified questions, two independent reviewers, kappa >= 0.6, error < 10%; no human ratings created.'})
observations=[
 {'key':['Bộ Ngoại giao','bộ trưởng chính thức'],'type':'endpoint_context','url':'https://vanban.chinhphu.vn/thanh-vien-chinh-phu-qua-cac-thoi-ky-68352?governId=3138','supports':'Cabinet listing through 2025-02-28 names Bùi Thanh Sơn; continuity at T1 still needs endpoint review.','retrieved_utc':NOW},
 {'key':['Bộ Ngoại giao','bộ trưởng chính thức'],'type':'endpoint_context','url':'https://vanban.chinhphu.vn/thanh-vien-chinh-phu-qua-cac-thoi-ky-68352?governId=3614','supports':'Lists Lê Hoài Trung as official minister from 2025-10-25 and acting from 2025-08-29; corroborates T2 context but appointments and identity still need review.','retrieved_utc':NOW},
 {'key':['thành phố Hà Nội','chủ tịch UBND'],'type':'t1_context','url':'https://hanoi.gov.vn/tin-tuc-su-kien-noi-bat/thong-tin-chi-dao-dieu-hanh-cua-ubnd-thanh-pho-chu-tich-ubnd-thanh-pho-ngay-31-12-2024-425010103221465.htm','supports':'Reports Trần Sỹ Thanh as city chairman in official 31/12/2024 decisions; publication date and exact T1 continuity need review.','retrieved_utc':NOW},
 {'key':['thành phố Hà Nội','chủ tịch UBND'],'type':'t2_context','url':'https://hanoi.gov.vn/tin-tuc-su-kien-noi-bat/ha-noi-khoa-so-ngan-sach-nam-2025-thu-hon-700000-ty-dong-dung-dau-ca-nuoc-425123120015079.htm','supports':'31/12/2025 city event identifies Vũ Đại Thắng as chairman.','retrieved_utc':NOW},
 {'key':['thành phố Hà Nội','chủ tịch UBND'],'type':'appointment_context','url':'https://www2.en.baochinhphu.vn/phe-chuan-ket-qua-bau-mien-nhiem-chuc-vu-chu-tich-ubnd-thanh-pho-ha-noi-1022512101110054.htm','supports':'Reports approval decision 2669/QĐ-TTg, signed 09/12/2025; original decision and effective date need review.','retrieved_utc':NOW},
 {'key':['thành phố Hà Nội','bí thư tỉnh/thành ủy'],'type':'t2_context','url':'https://hanoi.gov.vn/tin-tuc-su-kien-noi-bat/phat-huy-kinh-nghiem-dam-bao-hoan-thanh-giai-phong-mat-bang-cac-du-an-trong-diem-425123116235447.htm','supports':'City government publication 31/12/2025 19:32 identifies Nguyễn Duy Ngọc as secretary.','retrieved_utc':NOW},
 {'key':['thành phố Hà Nội','bí thư tỉnh/thành ủy'],'type':'t1_context','url':'https://thanglong.baochinhphu.vn/ha-noi-sap-xep-tinh-gon-bo-may-giam-5-so-2-dang-uy-khoi-103241213185514447.htm','supports':'Government article 13/12/2024 names Bùi Thị Minh Hoài as Hanoi secretary; continuity through T1 needs review.','retrieved_utc':NOW}]
save('targeted_evidence.json',observations)
facts=read(F/'candidate_facts.jsonl');sample=read(F/'sample_reviews.jsonl')
candidates=[]
for f in facts:
 if f['label']!='Updated':continue
 original=f.get('original_fact') or {}
 candidates.append({'fact_id':f['fact_id'],'subject':f['subject'],'subject_id':f.get('subject_qid') or original.get('subject_temp_id'),'relation':f['relation'],'old_value_T1':f.get('old_value'),'new_value_T2':f.get('object'),'effective_date':f.get('effective_date'),'intermediate_values':f.get('intermediate_values') or [],'evidence_T1':original.get('t1_evidence'),'evidence_T2':original.get('t2_evidence'),'source_ids':f.get('source_ids',[]),'domain':f.get('domain'),'label':'Updated','qid_candidates':original.get('qid_candidates'),'identity_evidence_status':'unverified','endpoint_status':'unverified','same_subject_relation_verified':False,'single_value_verified':False,'conditions':{},'prior_record':f,'evidence_additions':[z for z in observations if z['key']==[f['subject'],f['relation']]]})
review_path=R/'prompt06b_20261209/review.jsonl';review=read(review_path)
for r in review:
 a,b=r.get('t1_observed'),r.get('t2_observed')
 if not a or not b or a==b:continue
 key=(r['province'],r['office'],a,b);finger=hashlib.sha256(json.dumps(key,ensure_ascii=False).encode()).hexdigest()[:16]
 candidates.append({'fact_id':'PIVOT-06B-'+finger,'subject':r['province'],'subject_id':r.get('province_role_id'),'relation':r['office'],'old_value_T1':a,'new_value_T2':b,'effective_date':None,'intermediate_values':r.get('intermediate_observed') or [],'evidence_T1':r.get('t1_source'),'evidence_T2':r.get('t2_or_event_source'),'source_ids':['5'],'domain':'nhân sự','label':'Updated','candidate_origin':'two observed values; not proven endpoints','identity_evidence_status':'unverified','endpoint_status':'unverified','same_subject_relation_verified':False,'single_value_verified':False,'conditions':{},'review_source_file':str(review_path.relative_to(ROOT)),'review_source_record':r,'evidence_additions':[z for z in observations if z['key']==[r['province'],r['office']]]})
candidates=dedup_by_id(candidates)
# Human attestation is separate: automatic workflow never manufactures a PASS.
for x in candidates:
 ev=evaluate(x);x.update(validation_status=ev['verdict'],validation=ev,reviewer=None,checked_at_utc=NOW)
write('upd_candidates.jsonl',candidates)
write('upd_verified.jsonl',[x for x in candidates if x['validation_status']=='PASS'])
write('vi_upd_questions.jsonl',[])
drafts=[]
for x in candidates:
 if x['validation_status']=='UNVERIFIED':
  drafts.append({'question_id':'DRAFT-'+x['fact_id'],'fact_id':x['fact_id'],'question':'Tính đến hết ngày 31/12/2025, '+x['relation']+' của '+x['subject']+' là ai?','answer_candidate':x['new_value_T2'],'hop_labels':['U'],'status':'DRAFT_UNVERIFIED','domain':x['domain'],'reason':'Not fact verified or question reviewed; do not count as benchmark.'})
write('vi_upd_drafts.jsonl',drafts)
results=[]
for s in sample:
 src=s['source_verdict_record'];old=s['conditions']
 # Prior C2/C3 encode New-vs-Updated applicability, not the pivot's change-type/time pair.
 cs={}
 for k in ['C1','C4','C5']:
  z=old.get(k,{})
  cs[k]={'status':z.get('status','UNVERIFIED'),'evidence':z.get('evidence') or (src.get(k) if isinstance(src.get(k),dict) else None) or (src.get('evidence_urls') if k=='C1' else None)}
 cs['C2']={'status':'UNVERIFIED','evidence':None,'reason':'Old C2/C3 semantics differ from pivot; independent re-evaluation required.'}
 cs['C3']={'status':'UNVERIFIED','evidence':None,'reason':'Independent fact effective date and endpoint time check required.'}
 c=next((x for x in candidates if x['fact_id']==s['fact_id']),None)
 rec={'fact_id':s['fact_id'],'source_id':s['source_id'],'label':s['label'],'conditions':cs,'effective_date':c.get('effective_date') if c else None,'old_value_T1':c.get('old_value_T1') if c else None,'new_value_T2':c.get('new_value_T2') if c else None,'same_subject_relation_verified':False,'single_value_verified':False}
 v=evaluate(rec)
 results.append({**rec,**v,'prior_conditions_and_evidence':old,'prior_verdict':s['verdict'],'revision_T1':s.get('new_t1_revision_evidence'),'reviewer':'automated evidence triage (not human adjudication)','reviewed_at_utc':NOW,'next_evidence':['Verify each missing condition against primary evidence, identity and endpoint time'],'two_independent_reviewers':[None,None]})
write('label_validation_results.jsonl',results)
with (OUT/'manual_review_queue.jsonl').open('x',encoding='utf8') as f:
 for x in results:
  v={'fact_id':x['fact_id'],'source_id':x['source_id'],'conditions':x['conditions'],'verdict':x['verdict'],'next_evidence':x['next_evidence'],'reviewer_1':None,'reviewer_2':None,'independent_decisions':None};f.write(json.dumps(v,ensure_ascii=False)+'\n')
counts=collections.Counter(x['validation_status'] for x in candidates)
by_source={}
for sid in map(str,range(1,8)):
 ss=[x for x in candidates if sid in x['source_ids']]
 by_source[sid]={'candidate_attributions':len(ss),'both_endpoint_urls_present':sum(bool(x['evidence_T1'] and x['evidence_T2']) for x in ss),'both_endpoint_verified':sum(x.get('endpoint_status')=='verified' for x in ss),'PASS':sum(x['validation_status']=='PASS' for x in ss),'FAIL':sum(x['validation_status']=='FAIL' for x in ss),'UNVERIFIED':sum(x['validation_status']=='UNVERIFIED' for x in ss)}
gap={'candidate_distinct_by_id':len(candidates),'candidate_origin_existing':sum('prior_record' in x for x in candidates),'candidate_origin_observational_review':sum('review_source_record' in x for x in candidates),'both_endpoint_urls_present':sum(bool(x['evidence_T1'] and x['evidence_T2']) for x in candidates),'both_endpoints_verified':sum(x['endpoint_status']=='verified' for x in candidates),'candidate_verdicts':dict(counts),'verified_updated_facts':0,'official_vi_upd_questions':0,'draft_questions':len(drafts),'shortfall_verified_fact_target_150':150,'shortfall_official_question_minimum_200':200,'administrative_share':'NOT_MEASURABLE','personnel_share':'NOT_MEASURABLE','per_source':by_source,'warnings':['Review observations are not proven endpoint facts.','No semantic dedup where entity identity is unclear.','0 verified here is not proof of zero verified across all possible sources.']}
save('vi_upd_gap_report.json',gap)
scope=[{'rank':i+1,'item':n,'priority':'DEFER_FIRST_IF_NEEDED','decision':'proposed_defer_only_if_needed','impact':impact,'restore_condition':'after mandatory section 9, VI-UPD and earlier-priority obligations are funded and feasible'} for i,(n,impact) in enumerate([('RQ5/RQ6','optional cross-language and retrieval-decision analyses'),('DDR','dynamic retrieval comparison'),('real viwiki corpus','historical corpus research and week-5 T1 fact_pop remain required unless explicitly approved otherwise'),('4-hop questions','reduced hop coverage'),('closed models','reduced model coverage and closed-book analyses; protect section 9 closed-book tests')])]
save('scope_priority.json',{'priority_order':scope,'protected':['Section 9 label definition validation','VI-UPD'],'defer_status':'proposals only; no actual exemption or removal','week5_conflict':'real corpus and section 9 remain required unless supervisor approves a change'})
queue_paths=[R/'prompt03c1_20261208/administrative_centre_review.jsonl',R/'prompt03c2_20261208/leadership_review.jsonl',R/'prompt05b_20261209/inventory.jsonl',review_path,R/'prompt06b_20261209/timeline_observations.jsonl']
save('review_inventory.json',{'review_queues':[{'path':str(p.relative_to(ROOT)),'rows':len(read(p)),'sha256':sha(p)} for p in queue_paths],'note':'Review slots lacking a proven valid triple are not fact counts; scan is limited to enumerated source artifacts.'})
print(json.dumps({'section9_items':len(checklist),'sample':len(results),'sample_verdicts':dict(collections.Counter(x['verdict'] for x in results)),'gap':gap},ensure_ascii=False,indent=2))