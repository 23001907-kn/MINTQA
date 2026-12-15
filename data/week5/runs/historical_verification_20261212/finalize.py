import json,pathlib,hashlib,collections,os
P=pathlib.Path(__file__).resolve().parent; B=P.parent/'week5_final_sync_20261212'
def read(p): return [json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x.strip()]
def write(n,obj,lines=False):
 p=P/n;t=p.with_suffix(p.suffix+'.tmp')
 with t.open('w',encoding='utf8',newline='\n') as f:
  if lines:
   for x in obj:f.write(json.dumps(x,ensure_ascii=False)+'\n')
  else:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
  f.flush();os.fsync(f.fileno())
 os.replace(t,p)
rows=read(B/'sample_reviews_updated.jsonl');assert len(rows)==77
a={
'1669-1-007-manual02a4-02':(['phường Quảng Thanh','phường Lê Hồng Phong','xã Quang Trung (thành phố Thủy Nguyên)'],'phường Lê Hồng Phong'),
'S1-1654-023-origin-2':(['thị trấn Tri Tôn','xã Núi Tô','xã Châu Lăng'],'xã Núi Tô'),
'S1-1681-019-origin-1':(['xã Phổng Lập','xã Mường É'],'xã Phổng Lập'),
'S1-1683-051-origin-1':(['thị trấn Vân Tùng','xã Cốc Đán','xã Đức Vân'],'thị trấn Vân Tùng'),
'S1-1687-029-origin-3':(['thị trấn Càng Long','xã Mỹ Cẩm','xã Nhị Long Phú'],'xã Nhị Long Phú')}
out=[];changes=[];ids=[];upd=[]
for r in rows:
 c=r['conditions']; fid=r['fact_id']
 if c['C5']['status']=='UNKNOWN':
  e=c['C1'].get('evidence') or {}; opts,ans=a.get(fid,([],None))
  z={'fact_id':fid,'source_id':r['source_id'],'proposed_question':None,'candidate_answers':opts or None,'evidence':{k:e.get(k) for k in ('url','pdf_path','article','clause','page','quote')},'C5_status':'UNKNOWN','reason':'Chưa xác định đủ tập đáp án và câu hỏi duy nhất.'}
  if ans:
   others=[x for x in opts if x!=ans]
   q='Theo khoản '+str(e['clause'])+' Điều 1 Nghị quyết '+e['resolution']+', ngoài '+', '.join(others)+', đơn vị cũ nào còn góp phần hình thành '+r['subject']+'?'
   assert ans.casefold() not in q.casefold() and opts.count(ans)==1
   z.update(proposed_question=q,remaining_answer=ans,C5_status='PASS',reason='Khoản nguồn liệt kê các đơn vị; trừ các tiền thân khác, còn một đáp án; không lặp đáp án trong câu hỏi.')
   c['C5']={'status':'PASS','evidence':z};r['missing_evidence']=[x for x in r.get('missing_evidence',[]) if x.get('condition')!='C5'];changes.append({'fact_id':fid,'source_id':r['source_id'],'condition':'C5','old':'UNKNOWN','new':'PASS','evidence':z})
  out.append(z)
 if c['C4']['status']=='UNKNOWN':ids.append({'fact_id':fid,'source_id':r['source_id'],'subject':r['subject'],'object':r['object'],'status':'UNKNOWN','evidence':c['C4'].get('evidence')})
 if r['label']=='Updated' and c['C3']['status']=='UNKNOWN':upd.append({'fact_id':fid,'source_id':r['source_id'],'subject':r['subject'],'old_value':r.get('old_value'),'new_value':r['object'],'status':'UNKNOWN','prior_detail':str(B/'updated_fact_verification.jsonl')})
assert len(out)==47 and len(ids)==42 and len(upd)==4 and len(changes)==5
write('sample_reviews_updated.jsonl',rows,True);write('c5_question_uniqueness.jsonl',out,True);write('identity_remaining.jsonl',ids,True);write('updated_verification.jsonl',upd,True);write('condition_change_log.jsonl',changes,True);write('verdict_change_log.jsonl',[],True)
s={'conditions_unknown':dict(collections.Counter(k for r in rows for k,v in r['conditions'].items() if v['status']=='UNKNOWN')),'verdicts':dict(collections.Counter(r['verdict'] for r in rows)),'by_source':{s:dict(collections.Counter(r['verdict'] for r in rows if r['source_id']==s)) for s in sorted({r['source_id'] for r in rows})},'changes':len(changes)}
write('statistics.json',s)
write('requirements_remaining.json',{'source_checklist':str(B/'requirements_checklist.json'),'task1':'PARTIAL: bảy nguồn chưa đủ coverage, QID, effective date và dedup ngữ nghĩa','task2':'PARTIAL: các điều kiện chưa có chứng cứ; Wilson/yield NA với mẫu chưa đủ verdict','task3':'PARTIAL: thiếu corpus T1; F/R, Spearman T1 và 629 bot_stub chưa rõ','VI-UPD':'Giữ trong kế hoạch','stats':s})
(P/'teacher_decisions_needed.md').write_text('# Quyết định cần cô xác nhận\n\n- Ánh xạ relation hình thành từ sang Wikidata khi item dùng chung trước/sau 2025.\n- Chấp nhận câu hỏi loại trừ các tiền thân khác khi kiểm tra đáp án duy nhất? Năm C5 PASS dựa trên cách hỏi này; cần bảo đảm phù hợp thiết kế benchmark.\n- Quy tắc tương đương P580/P582/P585 với ngày đua F1.\n- Nguồn corpus lịch sử gần T1 và quy tắc median dương.\n',encoding='utf8')
cp=json.loads((P/'checkpoint.json').read_text(encoding='utf8'));cp.update(stage='reviews_committed',sample_rows=77,condition_changes=5,resume='python data/week5/runs/historical_verification_20261212/finalize.py');write('checkpoint.json',cp)
print(json.dumps(s,ensure_ascii=False))
