import json,pathlib,hashlib,collections
W=pathlib.Path('data/week5');P=W/'work/task2_batch_resolution_20261213'
a=[json.loads(x) for x in (W/'work/task2_closure_round2_20261213/sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()]
cases={'S1-1654-023-origin-2':('1654',23,3),'S1-1657-052-origin-4':('1657',52,4),'S1-1662-061-origin-1':('1662',61,5),'S1-1673-009-origin-3':('1673',9,2),'S1-1681-054-origin-2':('1681',54,4),'S1-1663-093-origin-3':('1663',93,7),'S1-1663-095-origin-2':('1663',95,7),'S1-1671-028-origin-3':('1671',28,3),'S1-1685-034-origin-2':('1685',34,4)}
changes=[]
for x in a:
 if x['fact_id'] not in cases:continue
 n,c,page=cases[x['fact_id']];e=x['conditions']['C1']['evidence'];assert x['conditions']['C4']['status']=='UNKNOWN' and e['clause']==c and e['page']==page
 pdf=pathlib.Path(e['pdf_path']); assert pdf.is_file()
 ev={'subject_temp_id':f'TEMP-NEW-NQ{n}-A1-C{c:03d}','object_temp_id':f'TEMP-OLD-{x["fact_id"]}','is_wikidata_qid':False,'subject':x['subject'],'object':x['object'],'basis':'Đọc trực tiếp khoản trên PDF ký số; định danh theo nghị quyết, khoản, loại đơn vị, tên và thành phần sắp xếp. Hai mã tách thực thể trước và sau dù trùng tên.','pdf_path':e['pdf_path'],'pdf_page':page,'article':1,'clause':c,'pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'quote':e['quote'],'url':e['url'],'scope':'toàn bộ diện tích và dân số'}
 x['conditions']['C4']={'status':'PASS','evidence':ev};x['missing_evidence']=[m for m in x.get('missing_evidence',[]) if m['condition']!='C4'];changes.append({'source_id':'1','fact_id':x['fact_id'],'condition':'C4','before':'UNKNOWN','after':'PASS','verdict':x['verdict'],'evidence':ev})
assert len(changes)==9
(P/'sample_reviews_updated.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in a),encoding='utf8');(P/'condition_changes.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in changes),encoding='utf8')
print('C4 changes',len(changes),'verdict',dict(collections.Counter(x['verdict'] for x in a)),'unknown',dict(collections.Counter(k for x in a for k,v in x['conditions'].items() if v['status']=='UNKNOWN')))
