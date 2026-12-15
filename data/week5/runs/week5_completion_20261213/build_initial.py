import pathlib,json,shutil,hashlib,random,collections
B=pathlib.Path('data/week5/runs/week5_source_completeness_20261212');P=pathlib.Path('data/week5/runs/week5_completion_20261213');P.mkdir(exist_ok=False)
for n in ['summary.py','base_summary.py','render_report.py','benchmark_gaps.json','popularity_results.jsonl','sample_reviews_updated.jsonl']:
 shutil.copy2(B/n,P/n)
source='https://xaydungchinhsach.chinhphu.vn/toan-van-nghi-quyet-so-1669-nq-ubtvqh15-sap-xep-cac-dvhc-cap-xa-cua-thanh-pho-hai-phong-nam-2025-119250616193209667.htm'
# Transcribed from PDF page 2. Each tuple identifies one old unit and the scope of its contribution.
d={
8:('phường Hồng Bàng',[('phường Hoàng Văn Thụ','toàn bộ'),('phường Minh Khai','toàn bộ'),('phường Phan Bội Châu','toàn bộ'),('phường Thượng Lý','toàn bộ'),('phường Sở Dầu','toàn bộ'),('phường Hùng Vương','toàn bộ'),('phường Gia Viên','một phần diện tích tự nhiên; không nêu dân số')], 'Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của các phường Hoàng Văn Thụ, Minh Khai, Phan Bội Châu, Thượng Lý, Sở Dầu, Hùng Vương và một phần diện tích tự nhiên của phường Gia Viên thành phường mới có tên gọi là phường Hồng Bàng.'),
9:('phường Hồng An',[('phường Quán Toan','toàn bộ'),('phường An Hồng','toàn bộ'),('phường An Hưng','một phần'),('phường Đại Bản','một phần'),('phường Lê Thiện','một phần'),('phường Tân Tiến','một phần')], 'Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của phường Quán Toan, phường An Hồng và một phần diện tích tự nhiên, quy mô dân số của các phường An Hưng, Đại Bản, Lê Thiện, Tân Tiến thành phường mới có tên gọi là phường Hồng An.'),
10:('phường Ngô Quyền',[('phường Máy Chai','toàn bộ'),('phường Vạn Mỹ','toàn bộ'),('phường Cầu Tre','toàn bộ'),('phường Gia Viên','một phần'),('phường Đông Khê','một phần')], 'Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của các phường Máy Chai, Vạn Mỹ, Cầu Tre, một phần diện tích tự nhiên, quy mô dân số của phường Gia Viên và phường Đông Khê thành phường mới có tên gọi là phường Ngô Quyền.'),
11:('phường Gia Viên',[('phường Đằng Giang','toàn bộ'),('phường Cầu Đất','một phần'),('phường Lạch Tray','một phần'),('phường Gia Viên','phần còn lại khoản 8 và 10'),('phường Đông Khê','phần còn lại khoản 10')], 'Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của phường Đằng Giang, một phần diện tích tự nhiên, quy mô dân số của phường Cầu Đất, phường Lạch Tray, phần còn lại của phường Gia Viên sau khi sắp xếp theo quy định tại khoản 8, khoản 10 Điều này và phần còn lại của phường Đông Khê sau khi sắp xếp theo quy định tại khoản 10 Điều này thành phường mới có tên gọi là phường Gia Viên.')}
old=[json.loads(x) for x in (B/'candidate_facts.jsonl').read_text(encoding='utf8').splitlines()]; byid={x['fact_id'] for x in old};assert len(byid)==len(old)==11743
for subj,units,q in d.values():assert not any(x['relation']=='hình thành từ' and x['subject'].startswith(subj+' (Hải Phòng') for x in old)
new=[]
for clause,(subj,units,quote) in d.items():
 for i,(obj,scope) in enumerate(units,1):
  fid=f'S1-1669-{clause:03}-origin-sourcecheck-{i:02}';assert fid not in byid
  new.append({'fact_id':fid,'source_id':'1','source_ids':['1'],'domain':'hành chính','label':'New','subject':subj+' (Hải Phòng, mới 2025)','subject_qid':None,'relation':'hình thành từ','object':obj+' (trước sắp xếp; cần định danh)','object_qid':None,'old_value':None,'intermediate_values':None,'effective_date':'2025-06-16','passed_date':'2025-06-16','doc_url':source,'quote':quote,'access_date':'2026-12-13','label_source':'official_doc','in_sample':False,'check_result':'UNVERIFIED','fail_reason':None,'checks_by_source':{},'input_universe':'signed resolution 1669 article 1 clauses 8–11; not in prior sample','original_fact':{'scope':scope,'resolution_effective_date':'2025-06-16','operation_date':'2025-07-01','caveat':'Nhãn New là ứng viên; chưa xác minh Wikidata T1, định danh và trùng ngữ nghĩa.'},'provenance':[{'source':'signed_resolution','path':'data/week5/runs/prompt02a_20261208/signed_resolutions/1669.pdf','article':1,'clause':clause,'page':2,'scope':scope,'document_effective_date':'2025-06-16','operation_date':'2025-07-01'}]})
assert len(new)==23
with (P/'candidate_facts.jsonl').open('w',encoding='utf8',newline='\n') as o:
 for x in old+new:o.write(json.dumps(x,ensure_ascii=False)+'\n')
fields='fact_id source_id domain relation label subject subject_qid object object_qid old_value effective_date passed_date doc_url intermediate_values quote access_date label_source in_sample check_result fail_reason'.split()
with (P/'candidate_facts_20_fields.jsonl').open('w',encoding='utf8',newline='\n') as o:
 for x in old+new:o.write(json.dumps({k:x.get(k) for k in fields},ensure_ascii=False)+'\n')
raw=[json.loads(x) for x in (B/'source1_new_updated.jsonl').read_text(encoding='utf8').splitlines()]+[{'fact':x} for x in new]
(P/'source1_new_updated.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in raw),encoding='utf8')
s=(P/'summary.py').read_text(encoding='utf8').replace('Nguon 1: them 21 New tam; 34 van ban chua kiem ke day du.','Nguon 1: them 23 New tam; 34 van ban chua kiem ke day du.')
s=s.replace("'UNKNOWN: '+' '.join", "'Mau nguon 1 cu: khong con dai dien universe moi; can kiem mau moi.', 'UNKNOWN: '+' '.join")
(P/'summary.py').write_text(s,encoding='utf8')
reviews=[json.loads(x) for x in (P/'sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()];comparison={}
for sid in '1234567':
 ids=sorted(x['fact_id'] for x in old+new if sid in x['source_ids']);assert len(ids)==len(set(ids))
 prev=sorted(x['fact_id'] for x in reviews if x['source_id']==sid);current=sorted(random.Random(20261204).sample(ids,min(30,len(ids))))
 digest=hashlib.sha256(('\n'.join(ids)+'\n').encode('utf8')).hexdigest()
 comparison[sid]={'universe_n':len(ids),'universe_ids_sha256':digest,'seed':20261204,'method':'Python random.Random(seed).sample over sorted fact IDs; fresh RNG per source','sample_old_ids':prev,'replay_ids_provisional':current,'same_sample':prev==current,'overlap':len(set(prev)&set(current)),'status':'SAMPLE_STALE_UNIVERSE_CHANGED' if prev!=current else 'REPRODUCED_ON_CURRENT_ID_UNIVERSE','warning':'ID universe provisional, semantic dedup and completeness unresolved; replay is diagnostic, not a newly verified sample.'}
(P/'sample_replay_audit.json').write_text(json.dumps(comparison,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'new':len(new),'universe1':comparison['1']['universe_n'],'overlap1':comparison['1']['overlap'],'source_status':{k:v['status'] for k,v in comparison.items()}},ensure_ascii=False))
