"""Inventory resolution 202/2025/QH15 without modifying earlier inputs."""
import argparse,csv,hashlib,json,re
from collections import Counter
from pathlib import Path
from src.week5_pipeline import adapt,allocate_temp_id,deduplicate,save_temp_registry
ROOT=Path(__file__).resolve().parents[1]; BASE=ROOT/'data/week5'
PDF='https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/6/202qh.signed.pdf'
GAZETTE='https://congbao.cdnchinhphu.vn/CongBaoCP/VanBan/2025/6/45050/56708-1-2025773-774202-2025-qh15.pdf'
UNTOUCHED=['tỉnh Cao Bằng','tỉnh Điện Biên','tỉnh Hà Tĩnh','tỉnh Lai Châu','tỉnh Lạng Sơn','tỉnh Nghệ An','tỉnh Quảng Ninh','tỉnh Thanh Hóa','tỉnh Sơn La','thành phố Hà Nội','thành phố Huế']
def readcsv(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pages(n):return [1] if n<=4 else [2] if n<=11 else [3] if n<=18 else [4]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run-id',required=True);a=ap.parse_args()
 if not re.fullmatch('[A-Za-z0-9_-]+',a.run_id):raise ValueError('invalid run-id')
 output=BASE/'runs'/a.run_id
 if output.exists():raise FileExistsError(output)
 paths=[BASE/'work/source2_mergers.csv',BASE/'work/source2_origin_candidates.csv',BASE/'source2/202_2025_QH15.pdf',BASE/'source2/202_2025_QH15.txt',BASE/'runs/prompt01_20261208_final/facts.jsonl',BASE/'runs/prompt02a4c_20261208/manifest_02a4c.json']
 hashes={str(p.relative_to(ROOT)):sha(p) for p in paths}; events=readcsv(paths[0]);rows=readcsv(paths[1]);assert len(events)==23 and len(rows)==52
 assert [int(x['clause']) for x in events]==list(range(1,24));assert sum(len(e['old_units'].split(' | ')) for e in events)==52
 assert len({e['new'].casefold() for e in events})==23 and len({x['fact_id'] for x in rows})==52
 registry={};facts=[];inventory=[];date_reviews=[];updated=[]
 for e in events:
  clause=int(e['clause']);new=e['new'];olds=e['old_units'].split(' | ');subject=new+' (mới 2025)';key=f'202-2025-QH15:article1:{clause}:new'
  new_id=allocate_temp_id(registry,key,PDF+'#page='+str(pages(clause)[0]))
  inventory.append({'subject':new,'type':'merged_new','article':1,'clause':clause,'signed_pdf_pages':pages(clause),'old_units':olds,'old_count':len(olds),'source_url':PDF,'subject_temp_id':new_id,'identity_status':'source_identity_recorded_qid_unresolved','new_and_old_same_name':any(x.casefold()==new.casefold() for x in olds)})
  date_reviews.append({'subject':subject,'subject_temp_id':new_id,'relation':'ngày thành lập','object_type':'date','object':None,'status':'date_value_pending_research_decision','resolution_passed_date':'2025-06-12','resolution_effective_date':'2025-06-12','government_operation_date':'2025-07-01','source_url':PDF,'source_article':2,'source_pages':[4,5],'reason':'Nghị quyết phân biệt ngày hiệu lực và ngày hoạt động; chưa chốt ngày làm giá trị P571.'})
  for i,old in enumerate(olds,1):
   fid=f'S2-{clause:02d}-part-{i}';matches=[x for x in rows if x['fact_id']==fid];assert len(matches)==1
   r=matches[0];assert r['subject']==subject and r['object']==old+' (trước sắp xếp 2025)' and r['relation']=='hình thành từ'
   f=adapt(r,'source2_origin',rows.index(r)+2,'source2_origin_candidates.csv');f.effective_date=None;f.subject_temp_id=new_id
   f.object_temp_id=allocate_temp_id(registry,f'202-2025-QH15:article1:{clause}:old:{i}',PDF+'#page='+str(pages(clause)[0]))
   f.provenance[0].update({'document_number':'202/2025/QH15','source_article':1,'source_clause':clause,'signed_pdf_pages':pages(clause),'signed_pdf_url':PDF,'official_gazette_url':GAZETTE,'source_verification_status':'verified_text_against_signed_pdf','source_fact_status':'provisional','previous_candidate_id':fid})
   f.review_reasons.extend(['qid_unverified','t1_wikidata_revision_unverified','fact_effective_date_selection_pending','dedup_identity_unverified']);facts.append(f)
 for name in UNTOUCHED:inventory.append({'subject':name,'type':'unchanged','article':1,'clause':24,'signed_pdf_pages':[4],'old_units':[],'old_count':0,'source_url':PDF,'subject_temp_id':None,'identity_status':'unresolved_qid_not_assigned','new_and_old_same_name':False})
 for unit in inventory:
  for relation in ('trung tâm hành chính','bí thư tỉnh ủy/thành ủy','chủ tịch UBND'):
   updated.append({'subject':unit['subject'],'relation':relation,'subject_group':unit['type'],'status':'identity_pending' if unit['type']=='merged_new' else 'endpoint_evidence_pending','old_value':None,'new_value':None,'intermediate_values':[],'t1_source':None,'t2_source':None,'effective_date':None,'is_fact':False,'potential_source5_overlap':relation!='trung tâm hành chính'})
 unique,dedup=deduplicate(facts);assert len(unique)==52 and len(inventory)==34 and len(updated)==102
 output.mkdir(exist_ok=False)
 def write(name,items):
  with (output/name).open('x',encoding='utf8',newline='\n') as f:
   for x in items:f.write(json.dumps(x.model_dump(mode='json') if hasattr(x,'model_dump') else x,ensure_ascii=False)+'\n')
 write('province_inventory.jsonl',inventory);write('formation_facts.jsonl',facts);write('formation_dedup.jsonl',unique);write('date_decision_queue.jsonl',date_reviews);write('updated_review_queue.jsonl',updated);save_temp_registry(output/'temp_registry.json',registry)
 result={'input_sha256':hashes,'inventory':{'merged':23,'unchanged':11,'total':34},'formation_events':23,'formation_facts':len(facts),'old_52_exact_id_and_role_matches':52,'new_formation_facts_missing':0,'old_formation_facts_contradicted':0,'formation_label_unverified':52,'two_verified_qids':0,'formation_fact_effective_date_known':0,'date_value_pending':23,'updated_review_slots_not_facts':len(updated),'updated_verified_facts':0,'temp_ids':len(registry),'dedup':dedup,'limitations':'Candidate extraction only; 52 exact source-row matches are not semantic identity dedup; no T1 revision or systematic QID mapping. Updated queue is not a fact count.'}
 with (output/'manifest.json').open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
 assert all(sha(ROOT/n)==h for n,h in hashes.items());print(json.dumps({k:v for k,v in result.items() if k!='input_sha256'},ensure_ascii=False))
if __name__=='__main__':main()
