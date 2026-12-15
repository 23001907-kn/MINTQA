import json,pathlib,csv,random,hashlib
P=pathlib.Path('data/week5/runs/week5_completion_20261213')
f=[json.loads(x) for x in (P/'candidate_facts.jsonl').read_text(encoding='utf8').splitlines()]
clauses={int(x['clause']):x for x in csv.DictReader(open('data/week5/work/source1_clauses.csv',encoding='utf-8-sig')) if x['resolution']=='1669'}
# Transcribed against signed resolution 1669 page 3.
d={
13:[('An Dương','toàn bộ'),('An Biên','phần còn lại khoản 12'),('Trần Nguyên Hãn','phần còn lại khoản 12'),('Vĩnh Niệm','phần còn lại khoản 12')],
14:[('Cát Bi','toàn bộ'),('Đằng Lâm','toàn bộ'),('Thành Tô','toàn bộ'),('Đằng Hải','toàn bộ'),('Tràng Cát','toàn bộ'),('Nam Hải','một phần'),('Đông Hải 2','một phần diện tích tự nhiên; không nêu dân số')],
15:[('Đông Hải 1','toàn bộ'),('Đông Hải 2','phần còn lại khoản 14'),('Nam Hải','phần còn lại khoản 14')],
16:[('Nam Sơn (quận Kiến An)','một phần'),('Đồng Hòa','một phần'),('Bắc Sơn','một phần'),('Trần Thành Ngọ','một phần'),('Văn Đẩu','một phần')],
17:[('Bắc Hà','toàn bộ'),('Ngọc Sơn','toàn bộ'),('thị trấn Trường Sơn','một phần diện tích tự nhiên; không nêu dân số'),('Nam Sơn (quận Kiến An)','phần còn lại khoản 16'),('Đồng Hòa','phần còn lại khoản 16'),('Bắc Sơn','phần còn lại khoản 16'),('Trần Thành Ngọ','phần còn lại khoản 16'),('Văn Đẩu','phần còn lại khoản 16')],
18:[('Minh Đức (quận Đồ Sơn)','toàn bộ'),('Bàng La','toàn bộ'),('Hợp Đức','toàn bộ'),('Vạn Hương','một phần'),('Ngọc Xuyên','một phần')],
19:[('Hải Sơn','toàn bộ'),('Tân Thành','một phần diện tích tự nhiên; không nêu dân số'),('Vạn Hương','phần còn lại khoản 18'),('Ngọc Xuyên','phần còn lại khoản 18')],
20:[('Đa Phúc','toàn bộ'),('Hưng Đạo','toàn bộ'),('Anh Dũng','một phần'),('Hải Thành','một phần')],
21:[('Hòa Nghĩa','toàn bộ'),('Tân Thành','phần còn lại khoản 19'),('Anh Dũng','phần còn lại khoản 20'),('Hải Thành','phần còn lại khoản 20')]}
assert sum(map(len,d.values()))==44
by={x['fact_id'] for x in f};new=[]
for c,items in d.items():
 r=clauses[c];sub=r['subject_candidate'];assert not any(x['relation']=='hình thành từ' and x['subject'].startswith(sub+' (Hải Phòng') for x in f)
 q=r['quote']
 for x,y in [('Điều nàythành','Điều này thành'),('vàmột','và một'),('2thành','2 thành'),('Sơn(quận','Sơn (quận'),('Ngọvà','Ngọ và'),('phườngNgọc','phường Ngọc'),('Sơn,một','Sơn, một'),('Xuyênthành','Xuyên thành'),(' .','.')]:q=q.replace(x,y)
 for i,(name,scope) in enumerate(items,1):
  obj=name if name.startswith('thị trấn ') else 'phường '+name;fid=f'S1-1669-{c:03}-origin-sourcecheck-{i:02}';assert fid not in by
  new.append({'fact_id':fid,'source_id':'1','source_ids':['1'],'domain':'hành chính','label':'New','subject':sub+' (Hải Phòng, mới 2025)','subject_qid':None,'relation':'hình thành từ','object':obj+' (trước sắp xếp; cần định danh)','object_qid':None,'old_value':None,'intermediate_values':None,'effective_date':'2025-06-16','passed_date':'2025-06-16','doc_url':r['url'],'quote':q,'access_date':'2026-12-13','label_source':'official_doc','in_sample':False,'check_result':'UNVERIFIED','fail_reason':None,'checks_by_source':{},'input_universe':'signed resolution 1669 article 1 clauses 13–21; not in prior sample','original_fact':{'scope':scope,'resolution_effective_date':'2025-06-16','operation_date':'2025-07-01','caveat':'Nhãn New là ứng viên; chưa xác minh Wikidata T1, định danh và trùng ngữ nghĩa.'},'provenance':[{'source':'signed_resolution','path':'data/week5/runs/prompt02a_20261208/signed_resolutions/1669.pdf','article':1,'clause':c,'page':3,'scope':scope,'document_effective_date':'2025-06-16','operation_date':'2025-07-01'}]})
assert len(new)==44
def write(p,rows):
 t=p.with_suffix('.tmp')
 with t.open('w',encoding='utf8',newline='\n') as o:
  for x in rows:o.write(json.dumps(x,ensure_ascii=False)+'\n')
 t.replace(p)
fields='fact_id source_id domain relation label subject subject_qid object object_qid old_value effective_date passed_date doc_url intermediate_values quote access_date label_source in_sample check_result fail_reason'.split()
write(P/'candidate_facts.jsonl',f+new);write(P/'candidate_facts_20_fields.jsonl',[{k:x.get(k) for k in fields} for x in f+new])
raw=[json.loads(x) for x in (P/'source1_new_updated.jsonl').read_text(encoding='utf8').splitlines()];write(P/'source1_new_updated.jsonl',raw+[{'fact':x} for x in new])
s=(P/'summary.py').read_text(encoding='utf8').replace('Nguon 1: them 23 New tam; 34 van ban chua kiem ke day du.','Nguon 1: them 67 New tam; 34 van ban chua kiem ke day du.')
(P/'summary.py').write_text(s,encoding='utf8')
reviews=[json.loads(x) for x in (P/'sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()]
comp={}
for sid in '1234567':
 ids=sorted(x['fact_id'] for x in f+new if sid in x['source_ids']);old=sorted(x['fact_id'] for x in reviews if x['source_id']==sid);chosen=sorted(random.Random(20261204).sample(ids,min(30,len(ids))))
 comp[sid]={'universe_n':len(ids),'universe_ids_sha256':hashlib.sha256(('\n'.join(ids)+'\n').encode('utf8')).hexdigest(),'seed':20261204,'method':'Python random.Random(seed).sample over sorted fact IDs; fresh RNG per source','sample_old_ids':old,'replay_ids_provisional':chosen,'same_sample':old==chosen,'overlap':len(set(old)&set(chosen)),'status':'SAMPLE_STALE_UNIVERSE_CHANGED' if old!=chosen else 'REPRODUCED_ON_CURRENT_ID_UNIVERSE','warning':'ID universe provisional, semantic dedup and completeness unresolved; replay is diagnostic, not a newly verified sample.'}
(P/'sample_replay_audit.json').write_text(json.dumps(comp,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'added':len(new),'added_this_turn':67,'source1_universe':comp['1']['universe_n'],'old_overlap':comp['1']['overlap']},ensure_ascii=False))
