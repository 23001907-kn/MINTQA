import collections,csv,hashlib,importlib.util,json,math,pathlib,subprocess,sys
from scipy.stats import spearmanr
P=pathlib.Path(__file__).resolve().parent
BASE=P
spec=importlib.util.spec_from_file_location('previous_summary',BASE/'base_summary.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
def read(n):return base.read(P/n)
def save(n,x):(P/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def matrix(rows):
 keys=['fact_pop_near_T1','vi_views_2024','vi_inlinks','sitelinks_T1','enwiki_views_2024'];rows=[x for x in rows if x['vi_views_12_months']];rho={};n={}
 for a in keys:
  rho[a]={};n[a]={}
  for b in keys:
   pair=[(x[a],x[b]) for x in rows if x[a] is not None and x[b] is not None];n[a][b]=len(pair);r=None
   if len(pair)>=3 and len({x for x,y in pair})>1 and len({y for x,y in pair})>1:
    r=float(spearmanr([x for x,y in pair],[y for x,y in pair]).statistic)
    if not math.isfinite(r):r=None
   rho[a][b]=r
 return {'keys':keys,'rho':rho,'n':n}
def calculate():
 facts=read('candidate_facts.jsonl');pop=read('popularity_results.jsonl');raw={i:base.read(p) for i,p in base.U.items()};raw[1].extend(base.read(P/'source1_new_updated.jsonl'));z=base.compute(facts,raw)
 z['raw_attribution']=sum(v['raw_available_universe_rows'] for v in z['rows']);z['unique_source_attribution']=sum(v['unique_source_fact_ids'] for v in z['rows']);z['date_attribution']=sum(v['effective_exact_day'] for v in z['rows']);z['date_unique']=sum(bool(x.get('effective_date')) for x in facts);z['qid_unique']='NA';z['confirmed_removed_source1_duplicates']=len(base.read('data/week5/runs/prompt07b_20261209/duplicate_confirmed.jsonl'));z['suspected_semantic_duplicates']='not quantified, review incomplete'
 by=collections.Counter(x['bot_stub'] for x in {r['subject_qid']:r for r in pop}.values());coverage={k:sum(x.get(k) is not None for x in pop) for k in ('fact_pop_near_T1','fact_pop_2026','fact_pop_2026_strict','vi_views_2024','vi_inlinks','sitelinks_T1','enwiki_views_2024','F_R')}
 z['popularity']={'sample':len(pop),'subjects':len({r['subject_qid'] for r in pop}),'restricted_property':sum(x['property_id'] in ('P17','P27','P495') for x in pop),'coverage':coverage,'legacy_zero':sum(x['fact_pop_2026']==0 for x in pop),'strict_zero':sum(x['fact_pop_2026_strict']==0 for x in pop),'bot':{k:by[k] for k in ['true','false','unknown']},'alias_ambiguous':sum(bool(x['alias_ambiguous_in_sample']) for x in pop)}
 reviews=read('sample_reviews_updated.jsonl');z['condition_unknown']=dict(collections.Counter(k for r in reviews for k,v in r['conditions'].items() if v['status']=='UNKNOWN'));z['verified_updated_ids']=len({f['fact_id'] for f in facts if f['label']=='Updated' and f.get('check_result')=='PASS'});
 z['matrix_before']=matrix(pop);z['matrix_after']=matrix([x for x in pop if x['bot_stub']!='true']);z['benchmark']=json.loads((P/'benchmark_gaps.json').read_text(encoding='utf8'));z['checkpoint']=json.loads(pathlib.Path('data/week5/runs/prompt11h_20261210/qa_report.json').read_text(encoding='utf8'))
 return z
def report(z):
 rows=z['rows'];p=z['popularity'];v=z['sample_verdicts']; cov=p['coverage'];fmt=lambda v:'NA' if v is None else f'{v:.3f}' if isinstance(v,float) else str(v)
 page1=['MINTQA-VI — BÁO CÁO TUẦN 5 — PARTIAL','1. Kiểm kê fact và mẫu (raw là universe có sẵn)','Nguon Nhan Raw Unique QID2 Ngay Mau PASS FAIL UNVER']
 for x in rows:page1.append(base.display_row(x))
 page1 += [f"Raw attribution={z['raw_attribution']}; unique attribution={z['unique_source_attribution']}; unique ID={z['total_unique_fact_ids']}.",f"Trung ID lien nguon={z['cross_source_same_id']}; da khu nguon 1={z['confirmed_removed_source1_duplicates']}; nghi ngo chua dinh luong.",f"Ngay theo attribution={z['date_attribution']}; ngay ID duy nhat={z['date_unique']}; QID2 ID={z['qid_unique']}.",f"New={z['labels'].get('New',0)}; Updated={z['labels'].get('Updated',0)}; KG-new={z['labels'].get('KG-new',0)}.",f"Mau PASS={v.get('PASS',0)}; FAIL={v.get('FAIL',0)}; UNVERIFIED={v.get('UNVERIFIED',0)}; Wilson=NA; yield=NA.",'So su kien=NA; danh tinh su kien va coverage chua duoc kiem chung.', 'Unique theo ID; danh tinh va trung ngu nghia chua duoc chung minh.','Nguon 2: ngay hieu luc van ban 12/06; hoat dong 01/07.','QID=NA: chua xac minh danh tinh; ngay la truong co san, chua xac minh het.']
 for x in rows:
  if x['wilson95'] is not None:
   page1.append('Source '+x['source_id']+' '+x['label']+' Wilson95=['+','.join(f'{v:.3f}' for v in x['wilson95'])+']; yield='+str(x['projected_yield']))
 page1.append('Mau nguon 1 cu: khong con dai dien universe moi; can kiem mau moi.');page1.append('UNKNOWN: '+' '.join(k+'='+str(z['condition_unknown'].get(k,0)) for k in ['C1','C2','C3','C4','C5']))
 b=z['benchmark'];page2=['2. Nguong benchmark: NOT_MEASURABLE neu chua co cau xac nhan']
 for c in b['criteria']:page2.append(c['criterion']+': '+c['requirement']+'; '+c['status'])
 page2.append('Updated PASS trong mau='+str(z['verified_updated_ids'])+'; tap VI-UPD chua du nguong.')
 q=b['question_bank'];page2 += [f"Cau nhap={q['questions_with_text']}; KEEP={q['quality']['KEEP_DRAFT']}; REVISE={q['quality']['REVISE']}; REJECT={q['quality']['REJECT']}.",'Khong tu tinh cau benchmark da xac nhan tu cau nhap hoac fact ung vien.','','3. Popularity (alias hien tai, dong xuat hien tu vung)',f"Mau fact={p['sample']}; chu the={p['subjects']}; P17/P27/P495={p['restricted_property']}.",f"Fact_pop T1={cov['fact_pop_near_T1']}/{p['sample']}; F/R={cov['F_R']}/{p['sample']}; cac gia tri khac la NA.",f"2026 legacy={cov['fact_pop_2026']}, zero={p['legacy_zero']}; strict={cov['fact_pop_2026_strict']}, zero={p['strict_zero']}.",f"vi_views={cov['vi_views_2024']}; vi_inlinks={cov['vi_inlinks']}; sitelinks T1={cov['sitelinks_T1']}; en_views={cov['enwiki_views_2024']}.",f"Bot true={p['bot']['true']}; false={p['bot']['false']}; unknown={p['bot']['unknown']} chu the.",'Dung unknown khong chung minh anh huong bot bang 0.', 'Bot theo loai: ty le NA do unknown; so false / unknown:', 'works 4/167; places 2/86; people 6/213;', 'organizations 1/155; events 0/8.']
 page3=['4. Spearman 5 x 5; loc vi_views du 12 thang; N la so cap', 'Thu tu: fact_pop_T1, vi_views, vi_inlinks, sitelinks_T1, en_views']
 for label,ma in [('TRUOC',z['matrix_before']),('SAU LOAI TRUE',z['matrix_after'])]:
  page3.append(label+' RHO')
  for a in ma['keys']:page3.append(' '.join(fmt(ma['rho'][a][b]) for b in ma['keys']))
  page3.append(label+' N')
  for a in ma['keys']:page3.append(' '.join(str(ma['n'][a][b]) for b in ma['keys']))
 page3 += ['Unknown duoc giu; khong suy ra tac dong bot bang 0.','T1 so voi 2026: NA, N=0. Cac fact co the chung chu the.']
 page4=['5. GIOI HAN VA BANG CHUNG CAN BO SUNG','T1: chua co corpus gan T1 du pham vi; fact_pop T1 va F/R de NA.','Wikidata: revision, property, dinh danh va evidence T1/T2 chua du.','QID literal: can quy dinh datatype; khong tao QID cho ngay.','Bot: can revision tao bai, quyen bot lich su va van ban T1.','Alias: truy xuat sau dump; khong khang dinh alias lich su.','Median duong: can nguoi huong dan quy dinh gia tri bang median.','Dedup: can xac minh dong nhat thuc the, quan he va thoi diem.','Cau hoi: can hop, domain, dung mot dap an va fact da kiem chung.','Nguon 1: them 67 New tam; 34 van ban chua kiem ke day du.','Nguon 3: hieu luc nghi quyet 18/02, hoat dong 01/03; chua gan ngay fact.','Nguon 6–7: pham vi va thoi gian da quet chua phu toan bo.','Bieu bang va bang chung: summary.json va sample_reviews_updated.jsonl.']
 page4 += ['DE XUAT CAN CO QUYET DINH:', 'Corpus T1: xac nhan snapshot cu nhat tai duoc va ngay thuc te.', 'Thieu QID: xac dinh chung cu lich su du de ket luan statement vang.', 'Median duong: quy dinh truong hop fact_pop bang median.', 'Sap nhap: chon quan he mot gia tri hoac giu nhieu gia tri.', 'Ngay: giu rieng hieu luc van ban va ngay bat dau hoat dong.', 'C5: 5 cau loai tru tien than khac CHO CO QUYET DINH.', 'Da dap an: sua ngu canh hoac loai khoi cau hoi don dap an.', 'VI-UPD: mo rong nguon Updated va kiem chung, khong cat tap.', 'Bot unknown: tiep tuc thu thap; bao cao pham vi khong chac chan.']
 return [page1,page2,page3,page4]
def main():
 z=calculate();save('summary.json',z);pages=report(z);save('report_lines.json',pages)
 with (P/'summary.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=z['rows'][0].keys());w.writeheader();w.writerows(z['rows'])
 if '--check-pdf' in sys.argv:
  py="import fitz,sys,json;print(json.dumps([p.get_text() for p in fitz.open(sys.argv[1])],ensure_ascii=False))"
  r=subprocess.run(['python','-c',py,str(P/'bao_cao_tuan5.pdf')],capture_output=True,text=True,encoding='utf8',check=True);actual=[x.replace("\u2010","-") for x in json.loads(r.stdout)]
  missing=[]
  for i,lines in enumerate(pages):
   hay=' '.join(actual[i].split()).replace('–','-').replace('—','-')
   for line in lines:
    needle=' '.join(line.split()).replace('–','-').replace('—','-')
    if needle not in hay:missing.append({'page':i+1,'line':line})
  result={'page_count':len(actual),'lines_checked':sum(map(len,pages)),'lines_missing':missing,'match':not missing and len(actual)==len(pages),'method':'Compare every canonical line generated from report data to extracted PDF pages; semantic correctness still needs evidence review'}
  save('pdf_comparison.json',result);print(json.dumps(result,ensure_ascii=False));sys.exit(0 if result['match'] else 1)
 print(json.dumps({k:z[k] for k in ['raw_attribution','unique_source_attribution','total_unique_fact_ids','cross_source_same_id','date_attribution','date_unique','confirmed_removed_source1_duplicates','sample_verdicts','popularity']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()