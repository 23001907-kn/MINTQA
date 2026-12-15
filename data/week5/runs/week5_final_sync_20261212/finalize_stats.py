import pathlib,json,collections,hashlib,datetime,math
P=pathlib.Path('data/week5/runs/week5_final_sync_20261212')
def load(n):
 with (P/n).open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def save(n,x):(P/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def savel(n,x):
 with (P/n).open('w',encoding='utf8',newline='\n') as f:
  for a in x:f.write(json.dumps(a,ensure_ascii=False)+'\n')
s=json.loads((P/'summary.json').read_text(encoding='utf8'));sample=load('sample_reviews_updated.jsonl');facts=load('candidate_facts.jsonl')
stat=[]
for sid in map(str,range(1,8)):
 rows=[x for x in sample if x['source_id']==sid];c=collections.Counter(x['verdict'] for x in rows);n=len(rows);N=sum(sid in f['source_ids'] for f in facts);rate=c['PASS']/n if n and not c['UNVERIFIED'] else None
 interval=None
 if rate is not None:
  z=1.959963984540054;den=1+z*z/n;mid=(rate+z*z/(2*n))/den;err=z*math.sqrt(rate*(1-rate)/n+z*z/(4*n*n))/den;interval=[mid-err,mid+err]
 stat.append({'source_id':sid,'N':N,'n':n,'PASS':c['PASS'],'FAIL':c['FAIL'],'UNVERIFIED':c['UNVERIFIED'],'rate':rate,'wilson95':interval,'projected_yield':N*rate if rate is not None else None})
save('source_sample_statistics.json',stat)
before={'C1':10,'C2':70,'C3':4,'C4':71,'C5':47};after=dict(collections.Counter(k for x in sample for k,v in x['conditions'].items() if v['status']=='UNKNOWN'))
save('condition_statistics.json',{'before_unknown':before,'after_unknown':after,'previous_verdicts':{'PASS':3,'FAIL':0,'UNVERIFIED':74},'current_verdicts':dict(collections.Counter(x['verdict'] for x in sample)),'new_wikidata_revisions_checked':0,'new_fact_identities_checked':len(load('new_condition_changes.jsonl')),'new_updated_fact_observations':3,'new_f1_date_review':1})
check=json.loads((P/'requirements_checklist.json').read_text(encoding='utf8'))
for x in check:
 if x['requirement_id']=='SAMPLE':x['missing_evidence']='74 verdict chưa quyết định; C4 còn 42 lượt';x['current_evidence']='sample_reviews_updated.jsonl'
 if x['requirement_id']=='UPDBENCH':x['missing_evidence']='1 Updated PASS trong mẫu; chưa có 150 fact Updated khác nhau và 200 câu hợp lệ'
 if x['requirement_id']=='PRODUCT1':x['current_evidence']='bao_cao_tuan5.pdf';x['missing_evidence']='bốn trang, 102 dòng đối chiếu; nhiều thống kê và ngưỡng chưa đo được'
 if x['requirement_id']=='PRODUCT2':x['current_evidence']='candidate_facts_20_fields.jsonl';x['missing_evidence']='11.720 ứng viên; evidence/source attribution chi tiết ở candidate_facts.jsonl'
save('requirements_checklist.json',check)
logs=[]
for c in load('new_condition_changes.jsonl'):logs.append({'fact_id':c['fact_id'],'source_id':c['source_id'],'operation':'manual_signed_pdf_clause_review','status':'C4_PASS','pdf':c['evidence']['source_pdf'],'page':c['evidence']['page'],'article':1,'clause':c['evidence']['clause']})
for id in ('S2-03A-UPD-CAOBANG-CHUTICH','S5-06A-UPD-QUANGNINH-BITHU','s4-05b-foreign-001'):logs.append({'fact_id':id,'operation':'official_source_recheck','status':'UNVERIFIED','detail':'xem additional observation tại updated_fact_verification.jsonl'})
logs.append({'fact_id':'S7-09B-F1-JPN2025-DATE','operation':'inspect_existing_t1_revision_and_official_schedule','status':'UNVERIFIED','detail':'P580/P582 cuối tuần, P585 vắng; tương đương ngữ nghĩa chưa xác định','new_api_request':False})
savel('execution_log.jsonl',logs)
print(json.dumps({'source_stats':stat,'conditions':after,'log_count':len(logs)},ensure_ascii=False))
