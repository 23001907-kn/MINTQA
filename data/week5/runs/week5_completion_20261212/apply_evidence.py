import json,pathlib,re,unicodedata,hashlib,datetime,collections
P=pathlib.Path('data/week5/runs/week5_completion_20261212');SRC=pathlib.Path('data/week5/final_three_tasks_20261211');PREV=pathlib.Path('data/week5/runs/label_verification_20261212')
def readl(p):
 with p.open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def savel(p,rows):
 temp=p.with_suffix(p.suffix+'.tmp')
 with temp.open('w',encoding='utf8',newline='\n') as f:
  for x in rows:f.write(json.dumps(x,ensure_ascii=False)+'\n')
 temp.replace(p)
def norm(s):return ' '.join(unicodedata.normalize('NFC',s or '').casefold().split())
def name(s):return re.sub(r'^(?:tỉnh|thành phố)\s+','',re.sub(r'\s*\([^)]*\)','',s or '').strip(),flags=re.I).strip()
def main():
 source=readl(SRC/'candidate_facts.jsonl');sample=readl(PREV/'sample_verification_final.jsonl')
 legal=(pathlib.Path('data/week5/source2/202_2025_QH15.txt')).read_text(encoding='utf8')
 byid={x['fact_id']:x for x in source};changes=[];issues=[]; n=0
 for x in source:
  if '2' not in x['source_ids'] or x['label']!='New':continue
  n+=1; m=re.fullmatch(r'S2-(\d+)-part-\d+',x['fact_id']); clause=int(m.group(1)) if m else None
  mat=re.search(r'(?m)^\s*'+str(clause)+r'\.\s+',legal) if clause else None
  if mat:
   end=re.search(r'(?m)^\s*(?:'+str(clause+1)+r'\.|Điều\s+2\.)',legal[mat.end():])
   txt=legal[mat.start():mat.end()+end.start() if end else min(len(legal),mat.start()+3000)]
  else:txt=''
  prov=x.get('provenance',[]);verified=any(p.get('source_verification_status')=='verified_text_against_signed_pdf' and str(p.get('source_clause'))==str(clause) for p in prov)
  first=re.split(r'\\s+thành\\s+(?:tỉnh|thành phố)',norm(txt),maxsplit=1)[0]
  if not (verified and norm(name(x['subject'])) in norm(txt) and norm(name(x['object'])) in first):
   issues.append({'fact_id':x['fact_id'],'clause':clause,'reason':'clause/name/provenance check failed; no date assignment'});continue
  previous=x.get('effective_date')
  x['effective_date']='2025-06-12'
  x['effective_date_basis']={'date':'2025-06-12','kind':'document_effective_date','document':'202/2025/QH15','article':2,'clause':1,'source_pdf':'data/week5/runs/week5_completion_20261212/qd_202_2025.pdf','page':4,'passed_date':'2025-06-12','government_operation_date':'2025-07-01','government_operation_basis':'Điều 2 khoản 2','caveat':'Ngày hiệu lực văn bản theo quy ước bảng fact; không tự đồng nhất là ngày hoạt động hoặc ngày thực thể hình thành theo mọi ngữ nghĩa.'}
  changes.append({'fact_id':x['fact_id'],'source_id':'2','field':'effective_date','old':previous,'new':x['effective_date'],'article1_clause':clause,'evidence_pdf_page':4,'date_kind':'document_effective_date','event_date_inferred':False})
 assert n==52
 updates={'S2-03A-UPD-QUANGNINH-CHUTICH':{'urls':['https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/2129-ttg.signed.pdf'],'local':'data/week5/runs/week5_completion_20261212/qd_2129_2025.pdf','position':'trang 1, Điều 1–2','reason':'Quyết định phê chuẩn ông Bùi Văn Khắng làm Chủ tịch UBND tỉnh Quảng Ninh; hiệu lực ngày ký 23/09/2025.'},'S5-06A-UPD-QUANGNINH-BITHU':{'urls':['https://xaydungchinhsach.chinhphu.vn/dong-chi-quan-minh-cuong-giu-chuc-vu-bi-thu-tinh-uy-quang-ninh-11925120310041018.htm'],'local':'data/week5/runs/week5_completion_20261212/quangninh_secretary_2025.html','position':'đoạn công bố Quyết định 2568-QĐNS/TW ngày 28/11/2025','reason':'Cổng Chính phủ công bố Quyết định của Bộ Chính trị chỉ định ông Quản Minh Cường giữ chức Bí thư Tỉnh ủy Quảng Ninh.'}}
 condition_changes=[]
 for r in sample:
  if r['fact_id'] not in updates:continue
  e=updates[r['fact_id']];old=r['conditions']['C1']['status'];r['conditions']['C1']={'status':'PASS','evidence':e};r['evidence_urls']=sorted(set(r.get('evidence_urls',[])+e['urls']));r['missing_evidence']=[z for z in r.get('missing_evidence',[]) if z['condition']!='C1'];r['previous_verdict']=r['verdict'];r['verification_timestamp_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();r['verification_method']='direct official decision/source inspection; other conditions unchanged';r['verifier_identity']='Codex agent';assert r['verdict']=='UNVERIFIED'
  fact=byid[r['fact_id']];cs=fact.get('checks_by_source',{}).get(r['source_id'],{});cs.get('conditions',{})['C1']='PASS';cs['new_C1_evidence']=e
  condition_changes.append({'fact_id':r['fact_id'],'source_id':r['source_id'],'condition':'C1','old':old,'new':'PASS','evidence':e,'verdict':'UNVERIFIED'})
 savel(P/'candidate_facts.jsonl',source);savel(P/'sample_verification_final.jsonl',sample);savel(P/'date_change_log.jsonl',changes);savel(P/'condition_change_log.jsonl',condition_changes);savel(P/'date_review_pending.jsonl',issues)
 fields='fact_id source_id domain relation label subject subject_qid object object_qid old_value effective_date passed_date doc_url intermediate_values quote access_date label_source in_sample check_result fail_reason'.split()
 savel(P/'candidate_facts_20_fields.jsonl',[{k:x.get(k) for k in fields} for x in source])
 print(json.dumps({'source2_reviewed':n,'updated_dates':len(changes),'pending_dates':issues,'condition_changes':len(condition_changes),'records':len(source)},ensure_ascii=False))
if __name__=='__main__':main()
