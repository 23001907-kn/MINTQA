"""Fetch bounded Wikidata source-2 identity evidence; never infer history."""
import argparse,hashlib,json,re,sys,time
from datetime import datetime,timezone
from pathlib import Path
from src.wikidata_client import WikidataClient,WikimediaError
from src.week5_pipeline import load_temp_registry
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'data/week5';OLD=BASE/'runs/prompt03a_20261208'
API='https://www.wikidata.org/w/api.php'
def read(path):return [json.loads(s) for s in path.read_text(encoding='utf8').splitlines() if s.strip()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def stamp():return datetime.now(timezone.utc).isoformat()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run-id',required=True);ap.add_argument('--resume',action='store_true');ap.add_argument('--history',action='store_true');ap.add_argument('--analyze',action='store_true');ap.add_argument('--finalize',action='store_true');ap.add_argument('--observe',action='store_true');a=ap.parse_args()
 if not re.fullmatch('[A-Za-z0-9_-]+',a.run_id):raise ValueError('invalid run id')
 out=BASE/'runs'/a.run_id
 if a.history:return fetch_history(out)
 if a.analyze:return analyze(out)
 if a.finalize:return finalize(out)
 if a.observe:return observe(out)
 if out.exists() and not a.resume:raise FileExistsError(out)
 if a.resume and (not (out/'search_responses.jsonl').is_file() or (out/'fetch_manifest.json').exists() or (out/'entity_responses.jsonl').exists()):raise ValueError('unsafe resume state')
 inputs=[p for p in OLD.iterdir() if p.is_file()]+[BASE/'source2/202_2025_QH15.pdf',BASE/'work/source2_mergers.csv',ROOT/'configs/config.yaml']
 hashes={str(p.relative_to(ROOT)):sha(p) for p in inputs};inv=read(OLD/'province_inventory.jsonl');facts=read(OLD/'formation_facts.jsonl');dates=read(OLD/'date_decision_queue.jsonl');reg=load_temp_registry(OLD/'temp_registry.json')
 assert len(inv)==34 and sum(x['type']=='merged_new' for x in inv)==23 and len(facts)==52 and len(dates)==23 and len(reg)==75
 cfg=(ROOT/'configs/config.yaml').read_text(encoding='utf8');agent=re.search(r'^\s*user_agent:\s*(.+)$',cfg,re.M);contact=re.search(r'^\s*contact:\s*(.+)$',cfg,re.M)
 if not agent or not contact:raise ValueError('configured Wikimedia contact required')
 c=WikidataClient(agent.group(1).strip(' \'"'),contact.group(1).strip(' \'"'),timeout=20,max_retries=1,delay=2)
 names=sorted({re.sub(r'^(?:tỉnh|thành phố)\s+','',v,flags=re.I).strip() for e in inv if e['type']=='merged_new' for v in [e['subject'],*e['old_units']]},key=str.casefold)
 assert len(names)==52
 
 previous=read(out/'search_responses.jsonl') if a.resume else []
 if not a.resume:out.mkdir(exist_ok=False)
 seen={r['search'] for r in previous};assert len(seen)==len(previous) and seen<=set(names)
 allids={x['id'] for r in previous if r['status']=='ok' for x in r['response'].get('search',[]) if re.fullmatch(r'Q[1-9]\d*',x.get('id',''))};ok=sum(r['status']=='ok' for r in previous);fail=len(previous)-ok
 with (out/'search_responses.jsonl').open('a' if a.resume else 'x',encoding='utf8',newline='\n') as f:
  for name in names:
   if name in seen:continue
   row={'search':name,'timestamp_utc':stamp(),'status':'error','response':None,'error':None}
   try:
    data=c.get_json(API,{'action':'wbsearchentities','search':name,'language':'vi','uselang':'vi','type':'item','limit':'12','format':'json'});row['response']=data;row['status']='ok';allids.update(x['id'] for x in data.get('search',[]) if re.fullmatch(r'Q[1-9]\d*',x.get('id','')));ok+=1
   except (WikimediaError,ValueError,KeyError) as e:row['error']=str(e);fail+=1
   f.write(json.dumps(row,ensure_ascii=False)+'\n');f.flush();print('search',ok+fail,row['status'],flush=True)
 with (out/'entity_responses.jsonl').open('x',encoding='utf8',newline='\n') as f:
  ids=sorted(allids,key=lambda x:int(x[1:]))
  for i in range(0,len(ids),50):
   batch=ids[i:i+50];row={'ids':batch,'timestamp_utc':stamp(),'status':'error','response':None,'error':None}
   try:row['response']=c.get_json(API,{'action':'wbgetentities','ids':'|'.join(batch),'props':'labels|descriptions|aliases|claims|sitelinks','languages':'vi|en','redirects':'yes','format':'json'});row['status']='ok'
   except WikimediaError as e:row['error']=str(e)
   f.write(json.dumps(row,ensure_ascii=False)+'\n');f.flush();print('entities',i,len(batch),row['status'],flush=True)
 with (out/'fetch_manifest.json').open('x',encoding='utf8') as f:json.dump({'input_sha256':hashes,'queries':len(names),'successful':ok,'failed':fail,'candidate_ids':len(allids),'query_delay_seconds':2,'historical_claim':'not_yet_checked'},f,ensure_ascii=False,indent=2)
 assert all(sha(ROOT/n)==h for n,h in hashes.items())
def namekey(s):
 return re.sub(r"^(?:tỉnh|thành phố)\s+",'',s,flags=re.I).strip().casefold()

def candidates(row):
 """Return plausible exact-label VN administrative items, not verified QIDs."""
 if row.get('status')!='ok':return []
 result=[]
 for item in row['response'].get('search',[]):
  label=item.get('label','');desc=item.get('description','').casefold()
  if namekey(label)!=namekey(row['search']):continue
  if not (desc.startswith('tỉnh ') or desc.startswith('thành phố trực thuộc trung ương') or 'province of vietnam' in desc or 'municipality of vietnam' in desc):continue
  if any(t in desc for t in ('trung quốc','trung hoa','nhà thanh','china')):continue
  result.append({'qid':item['id'],'label':label,'description':item.get('description',''),'url':'https://www.wikidata.org/wiki/'+item['id']})
 return result

def fetch_history(out):
 if not (out/'fetch_manifest.json').exists():raise ValueError('fetch incomplete')
 target=out/'history_responses.jsonl'
 if target.exists():raise FileExistsError(target)
 rows=read(out/'search_responses.jsonl');ids=sorted({x['qid'] for row in rows for x in candidates(row)},key=lambda q:int(q[1:]))
 cfg=(ROOT/'configs/config.yaml').read_text(encoding='utf8');agent=re.search(r'^\s*user_agent:\s*(.+)$',cfg,re.M);contact=re.search(r'^\s*contact:\s*(.+)$',cfg,re.M)
 if not agent or not contact:raise ValueError('configured Wikimedia contact required')
 client=WikidataClient(agent.group(1).strip(' \'"'),contact.group(1).strip(' \'"'),timeout=20,max_retries=1,delay=2)
 with target.open('x',encoding='utf8',newline='\n') as f:
  for number,qid in enumerate(ids,1):
   row={'qid':qid,'requested_cutoff_utc':'2024-12-31T16:59:59Z','timestamp_utc':stamp(),'status':'error','response':None,'error':None}
   try:
    data=client.get_json(API,{'action':'query','prop':'revisions','titles':qid,'rvstart':'2024-12-31T16:59:59Z','rvdir':'older','rvlimit':'1','rvprop':'ids|timestamp|content','rvslots':'main','format':'json','formatversion':'2'})
    if 'error' in data:row['error']=str(data['error'])
    elif 'query' not in data:row['error']='missing query in response'
    else:row['status']='ok';row['response']=data
   except WikimediaError as e:row['error']=str(e)
   f.write(json.dumps(row,ensure_ascii=False)+'\n');f.flush();print('revision',number,'of',len(ids),row['status'],flush=True)

def dual_area(entity):
 """Current item explicitly has different area values ending/starting in 2025."""
 before=[];after=[]
 for claim in entity.get('claims',{}).get('P2046',[]):
  amount=claim.get('mainsnak',{}).get('datavalue',{}).get('value',{}).get('amount')
  for key,target in (('P582',before),('P580',after)):
   for q in claim.get('qualifiers',{}).get(key,[]):
    t=q.get('datavalue',{}).get('value',{}).get('time','')
    if t.startswith('+2025-') and amount:target.append({'amount':amount,'time':t,'statement_id':claim.get('id')})
 return {'before':before,'after':after} if before and after and any(x['amount']!=y['amount'] for x in before for y in after) else None

def analyze(out):
 from collections import Counter
 from src.week5_pipeline import allocate_temp_id
 import copy
 outputs=['identity_review.jsonl','fact_history_review.jsonl','date_review.jsonl','analysis_manifest.json']
 if any((out/x).exists() for x in outputs):raise FileExistsError('analysis output exists')
 fmeta=json.loads((out/'fetch_manifest.json').read_text(encoding='utf8'))
 if not (out/'history_responses.jsonl').is_file():raise ValueError('history not fetched')
 searches=read(out/'search_responses.jsonl');ents=read(out/'entity_responses.jsonl');history=read(out/'history_responses.jsonl');inv=read(OLD/'province_inventory.jsonl');facts=read(OLD/'formation_facts.jsonl');dates=read(OLD/'date_decision_queue.jsonl');registry=load_temp_registry(OLD/'temp_registry.json')
 assert len(searches)==52 and len(facts)==52 and len(dates)==23 and len(registry)==75
 byname={namekey(x['search']):x for x in searches};entity={q:v for b in ents if b['status']=='ok' for q,v in b['response'].get('entities',{}).items()};hist={x['qid']:x for x in history}
 original=copy.deepcopy(registry)
 for key in reversed(list(registry)):assert allocate_temp_id(registry,key,'ignored because registry key exists')==original[key]['id']
 assert registry==original and len({v['id'] for v in registry.values()})==75
 def histinfo(qid):
  row=hist.get(qid)
  if not row:return {'status':'not_queried'}
  if row['status']!='ok':return {'status':'api_error','error':row.get('error')}
  pages=row.get('response',{}).get('query',{}).get('pages',[]);revs=pages[0].get('revisions',[]) if pages else []
  if not revs:return {'status':'no_revision_returned','error':'not proof of statement absence'}
  r=revs[0];assert r.get('timestamp','')<='2024-12-31T16:59:59Z'
  return {'status':'revision_retrieved','revid':r.get('revid'),'timestamp':r.get('timestamp'),'url':'https://www.wikidata.org/w/index.php?oldid='+str(r.get('revid'))}
 roles=[];bytemp={}
 for e in inv:
  if e['type']!='merged_new':continue
  n=e['clause'];units=[('new',e['subject'],None)]+[('old',x,i) for i,x in enumerate(e['old_units'],1)]
  for role,name,index in units:
   key=f'202-2025-QH15:article1:{n}:'+('new' if role=='new' else f'old:{index}');temp=registry[key]['id'];search=byname.get(namekey(name));cs=candidates(search) if search else []
   area=[{'qid':c['qid'],**dual_area(entity.get(c['qid'],{}))} for c in cs if dual_area(entity.get(c['qid'],{}))]
   same=any(namekey(name)==namekey(z) for z in e['old_units']) and namekey(name)==namekey(e['subject'])
   status='qid_conflict' if same and area else ('qid_candidate' if cs else 'identity_unresolved')
   reason=('Item ứng viên có hai diện tích trước/sau quanh 2025 trên cùng QID; cần tách thực thể nghiên cứu.' if status=='qid_conflict' else 'Cần đối chiếu loại, địa giới và lịch sử; kết quả tìm kiếm chưa phải định danh xác minh.' if cs else 'Không có ứng viên đủ tiêu chí sau lọc hoặc tra cứu lỗi; không kết luận không có QID.')
   record={'name':name,'role':role,'article1_clause':n,'registry_key':key,'temp_id':temp,'qid_status':status,'verified_qid':None,'qid_candidates':cs,'query_timestamp_utc':search.get('timestamp_utc') if search else None,'search_status':search.get('status') if search else 'not_queried','reason':reason,'same_name_new_old':same,'dual_area_evidence':area,'historical_revisions':[{'qid':c['qid'],**histinfo(c['qid'])} for c in cs],'official_evidence':registry[key]['evidence']}
   roles.append(record);bytemp[temp]=record
 assert len(roles)==75 and len(bytemp)==75
 historyfacts=[]
 for fact in facts:
  subj=bytemp[fact['subject_temp_id']];obj=bytemp[fact['object_temp_id']];targets={x['qid'] for x in obj['qid_candidates']};statements=[]
  for sc in subj['qid_candidates']:
   for c in entity.get(sc['qid'],{}).get('claims',{}).get('P1365',[]):
    target=c.get('mainsnak',{}).get('datavalue',{}).get('value',{}).get('id')
    if target in targets:statements.append({'subject_candidate_qid':sc['qid'],'property':'P1365','object_candidate_qid':target,'statement_id':c.get('id'),'qualifiers':c.get('qualifiers',{}),'evidence_status':'current_item_candidate_not_verified_research_equivalence'})
  historyfacts.append({'fact_id':fact['fact_id'],'subject_temp_id':fact['subject_temp_id'],'object_temp_id':fact['object_temp_id'],'subject_status':subj['qid_status'],'object_status':obj['qid_status'],'subject_qid':None,'object_qid':None,'historical_status':'relation_mapping_unresolved','relation_mapping_status':'relation_mapping_unresolved','current_p1365_candidates':statements,'historical_revisions':subj['historical_revisions'],'historical_evidence_limit':'Revision item là bối cảnh; chưa đủ định danh và ánh xạ quan hệ để kết luận statement có/vắng.','label_status':'provisional','official_provenance':fact['provenance']})
 dateout=[]
 for d in dates:
  dateout.append({**d,'passed_date':d['resolution_passed_date'],'document_effective_date':d['resolution_effective_date'],'operation_start_date':d['government_operation_date'],'founding_date':None,'object_type':'date','object':None,'valid_filled_date_literal':False,'confidence':'unresolved','status':'decision_pending','evidence_quote':'Nghị quyết có hiệu lực từ ngày được thông qua; chính quyền địa phương ở các tỉnh, thành phố hình thành sau sắp xếp chính thức hoạt động từ ngày 01 tháng 7 năm 2025.','evidence_url':'https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/6/202qh.signed.pdf#page=4','reason':'Điều 2 không ghi riêng ngày thành lập từng đơn vị; không tự đồng nhất ngày hoạt động hoặc hiệu lực với ngày thành lập.'})
 def write(name,rows):
  with (out/name).open('x',encoding='utf8',newline='\n') as f:
   for row in rows:f.write(json.dumps(row,ensure_ascii=False)+'\n')
 write('identity_review.jsonl',roles);write('fact_history_review.jsonl',historyfacts);write('date_review.jsonl',dateout)
 counts=Counter(x['qid_status'] for x in roles);hcounts=Counter(x['historical_status'] for x in historyfacts);revisions=Counter(histinfo(x['qid'])['status'] for x in history)
 meta={'input_sha256':fmeta['input_sha256'],'role_count':len(roles),'role_status':dict(counts),'same_name_pairs':23,'conflict_pairs':sum(x['qid_status']=='qid_conflict' and x['role']=='new' for x in roles),'fact_count':len(historyfacts),'historical_status':dict(hcounts),'verified_new':0,'provisional':52,'both_verified_qids':0,'one_verified_qid':0,'not_two_verified_qids':52,'fact_date_verified':0,'date_records':len(dateout),'founding_date_verified':0,'date_pending':23,'filled_valid_date_literals':0,'registry_stable_reversed_order':True,'revision_queries':len(history),'revision_status':dict(revisions),'current_p1365_candidate_facts':sum(bool(x['current_p1365_candidates']) for x in historyfacts),'scope_warning':'No historical absence is asserted; candidate QIDs and P1365 require independent identity and predicate validation.'}
 with (out/'analysis_manifest.json').open('x',encoding='utf8') as f:json.dump(meta,f,ensure_ascii=False,indent=2)
 print(json.dumps({k:v for k,v in meta.items() if k!='input_sha256'},ensure_ascii=False))

def snapshot_area_conflict(qid,entity,history):
 """Recognize an old and a new footprint on one item across two snapshots."""
 if not history or history.get('status')!='ok':return None
 pages=history.get('response',{}).get('query',{}).get('pages',[]);revs=pages[0].get('revisions',[]) if pages else []
 if not revs:return None
 try:old=json.loads(revs[0]['slots']['main']['content'])
 except (ValueError,KeyError,TypeError):return None
 def areas(e):
  return sorted({c.get('mainsnak',{}).get('datavalue',{}).get('value',{}).get('amount') for c in e.get('claims',{}).get('P2046',[]) if c.get('mainsnak',{}).get('datavalue',{}).get('value',{}).get('amount')})
 oldareas=areas(old);newareas=areas(entity)
 replacements=[]
 for c in entity.get('claims',{}).get('P1365',[]):
  times=[x.get('datavalue',{}).get('value',{}).get('time','') for x in c.get('qualifiers',{}).get('P585',[])]
  if any(t.startswith('+2025-') for t in times):replacements.append({'statement_id':c.get('id'),'times':times})
 if oldareas and newareas and set(oldareas).isdisjoint(newareas) and replacements:
  return {'qid':qid,'old_revision':revs[0].get('revid'),'old_revision_timestamp':revs[0].get('timestamp'),'old_area_amounts':oldareas,'current_area_amounts':newareas,'current_2025_replacements':replacements,'scope':'same QID, two footprints; candidates need identity resolution'}
 return None

def finalize(out):
 from collections import Counter
 rows=read(out/'identity_review.jsonl');facts=read(out/'fact_history_review.jsonl');h={x['qid']:x for x in read(out/'history_responses.jsonl')};entities={q:v for x in read(out/'entity_responses.jsonl') if x['status']=='ok' for q,v in x['response'].get('entities',{}).items()};changed=[]
 for row in rows:
  if not row['same_name_new_old'] or row['qid_status']=='qid_conflict':continue
  evidence=[v for c in row['qid_candidates'] if (v:=snapshot_area_conflict(c['qid'],entities.get(c['qid'],{}),h.get(c['qid'])))]
  if evidence:
   row['qid_status']='qid_conflict';row['reason']='Revision T1 và item hiện tại có diện tích khác nhau; item hiện tại có P1365 mốc năm 2025. Cần tách thực thể nghiên cứu.';row['snapshot_area_evidence']=evidence;changed.append(row['temp_id'])
 bytemp={x['temp_id']:x for x in rows}
 for x in facts:x['subject_status']=bytemp[x['subject_temp_id']]['qid_status'];x['object_status']=bytemp[x['object_temp_id']]['qid_status']
 for name,data in [('identity_final.jsonl',rows),('fact_history_final.jsonl',facts)]:
  with (out/name).open('x',encoding='utf8',newline='\n') as f:
   for x in data:f.write(json.dumps(x,ensure_ascii=False)+'\n')
 before=json.loads((out/'analysis_manifest.json').read_text(encoding='utf8'));before.update(role_status=dict(Counter(x['qid_status'] for x in rows)),conflict_pairs=sum(x['qid_status']=='qid_conflict' and x['role']=='new' for x in rows),additional_snapshot_conflict_roles=changed)
 with (out/'final_manifest.json').open('x',encoding='utf8') as f:json.dump(before,f,ensure_ascii=False,indent=2)
 print(json.dumps({k:v for k,v in before.items() if k!='input_sha256'},ensure_ascii=False))

def observe(out):
 """Record raw P1365 values in candidate revisions, never infer fact absence."""
 roles={x['temp_id']:x for x in read(out/'identity_final.jsonl')};facts=read(out/'fact_history_final.jsonl');hist={x['qid']:x for x in read(out/'history_responses.jsonl')};observations=[]
 for fact in facts:
  subj=roles[fact['subject_temp_id']];obj=roles[fact['object_temp_id']];target_ids={x['qid'] for x in obj['qid_candidates']};checks=[]
  for candidate in subj['qid_candidates']:
   h=hist.get(candidate['qid']);entry={'subject_candidate_qid':candidate['qid'],'target_candidate_qids':sorted(target_ids),'status':'revision_unavailable','revision_id':None,'revision_timestamp':None,'p1365_statement_ids':[],'matching_p1365_statement_ids':[],'qualifiers_in_revision':[]}
   if h and h['status']=='ok':
    pages=h.get('response',{}).get('query',{}).get('pages',[]);revs=pages[0].get('revisions',[]) if pages else []
    if revs:
     rev=revs[0]
     try:
      data=json.loads(rev['slots']['main']['content']);claims=data.get('claims',{}).get('P1365',[]);entry.update(status='candidate_revision_inspected',revision_id=rev.get('revid'),revision_timestamp=rev.get('timestamp'),p1365_statement_ids=[x.get('id') for x in claims])
      for c in claims:
       value=c.get('mainsnak',{}).get('datavalue',{}).get('value',{}).get('id')
       if value in target_ids:entry['matching_p1365_statement_ids'].append(c.get('id'));entry['qualifiers_in_revision'].append(c.get('qualifiers',{}))
     except (KeyError,TypeError,ValueError) as e:entry.update(status='revision_parse_error',error=str(e))
   checks.append(entry)
  observations.append({'fact_id':fact['fact_id'],'checks':checks,'research_status':'relation_mapping_unresolved','interpretation':'Kết quả P1365 trên các QID ứng viên chỉ là quan sát, không xác minh QID, ánh xạ quan hệ hoặc kết luận fact vắng tại T1.'})
 target=out/'historical_property_observations.jsonl'
 with target.open('x',encoding='utf8',newline='\n') as f:
  for row in observations:f.write(json.dumps(row,ensure_ascii=False)+'\n')
 print(json.dumps({'facts':len(observations),'with_matching_candidate_P1365':sum(any(c['matching_p1365_statement_ids'] for c in r['checks']) for r in observations),'without_match_not_interpreted_as_absence':sum(not any(c['matching_p1365_statement_ids'] for c in r['checks']) for r in observations)},ensure_ascii=False))

if __name__=='__main__':main()
