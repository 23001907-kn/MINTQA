import json,pathlib,re,unicodedata,collections,hashlib
W=pathlib.Path('data/week5');O=W/'work/recovery_20261216'; E=W/'work/task13_execution_20261214'; D=W/'delivery_current'
read=lambda p:[json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x]
allrows=read(D/'candidate_facts_20_fields.jsonl'); rows=read(E/'new_candidates.jsonl'); ev={x['fact_id']:x for x in read(E/'evidence.jsonl')}; old=[x for x in allrows if x['fact_id'] not in ev and x['source_id']=='1' and x['relation']=='hình thành từ']
def norm(x): return ' '.join(unicodedata.normalize('NFC',x).casefold().split())
def bare(x): return norm(re.sub(r'\s*\(trước sắp xếp; cần định danh\)$','',x))
assert len(rows)==len(ev)==146
result=[]
for r in rows:
 e=ev[r['fact_id']]; cl=e['clause']; subject=r['subject']; obj=bare(r['object']); quote=norm(e['quote']); same=[x for x in rows if x['fact_id']!=r['fact_id'] and ev[x['fact_id']]['clause']==cl and bare(x['object'])==obj]; prior=[x['fact_id'] for x in old if norm(x['subject'])==norm(subject) and bare(x['object'])==obj];
 # The reviewed scope is this clause in the signed resolution. It is not a global dedup verdict.
 name=re.sub(r'^(xã|phường|thị trấn) ', '', obj); canon=lambda x:x.replace('thuỵ','thụy'); status='UNRESOLVED' if same or prior or canon(name) not in canon(quote) else 'VERIFIED_UNIQUE_IN_REVIEWED_SCOPE'
 result.append({'fact_id':r['fact_id'],'status':status,'reviewed_scope':f'NQ 1656/2025, Điều 1 khoản {cl}; 146 candidate batch and exact recorded subject/object cross-check against existing source 1; cross-resolution identity unresolved', 'subject_identity':{'legal_document':'1656/NQ-UBTVQH15','article':1,'clause':cl,'role':'new','name':subject,'province':'Hà Nội'},'object_identity':{'role':'old','name_as_in_clause':obj,'location':'Hà Nội trước sắp xếp; cấp huyện cần xác minh khi không nêu trong khoản','legal_context':f'1656/NQ-UBTVQH15 Điều 1 khoản {cl}','scope':e['scope']},'semantic_key':[f'1656:1:{cl}:new', 'hình thành từ',f'1656:1:{cl}:old-mention:{obj}'],'same_clause_collisions':same,'existing_exact_record_candidates':prior,'signed_pdf_sha256':e['signed_pdf_sha256'],'signed_pdf_pages':e['signed_pdf_pages'],'quote':e['quote'],'limitations':'Phân biệt vai trò và khoản, không chứng nhận QID, địa bàn cũ, trùng ngữ nghĩa xuyên khoản/nghị quyết, tính đầy đủ hoặc C1–C5.'})
(O/'nq1656_scoped_review.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in result),encoding='utf8')
print(dict(collections.Counter(x['status'] for x in result)))

