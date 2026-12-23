import json,pathlib,collections,re,unicodedata,urllib.parse
p=pathlib.Path('data/week5');w=p/'work/batch5000_20261220';read=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()]
f=read(p/'delivery_current/candidate_facts_20_fields.jsonl');prev={x['fact_id'] for x in read(p/'work/batch1000_20261220/fact_mapping.jsonl')};audit=read(p/'work/sprint06_20261218/automated_clause_reconciliation.jsonl');a={}
for row in audit:
 for fid in row['origin_ids']:
  if fid in a:a[fid]=None
  else:a[fid]=row
norm=lambda s:re.sub(r'[^\w]','',unicodedata.normalize('NFC',s or '').casefold())
triage={(z['resolution'],z['clause']):z for z in read(p/'work/completion_sprint_20261217/source1_batch_clause_triage.jsonl')}
result=[];counts=collections.Counter();scope=collections.Counter(); batch=[]
for x in f:
 if x['fact_id'] in prev:continue
 batch.append(x)
 if x['source_id']!='1' or x['relation']!='hình thành từ':counts['other_source_or_relation']+=1;continue
 if x['label_source'] is not None:counts['already_labelled_source']+=1;continue
 q=a.get(x['fact_id'])
 if not q or not q['source_quote']:counts['no_clause_quote']+=1;continue
 if q['subject']!=x['subject']:counts['subject_mismatch']+=1;continue
 host=urllib.parse.urlparse(x['doc_url'] or '').netloc.lower()
 if host not in {'xaydungchinhsach.chinhphu.vn','congbaocdn.chinhphu.vn'}:counts['source_url_not_official']+=1;continue
 candidate_quote=norm(x['quote']); official_quote=norm(q['source_quote'])
 if not candidate_quote or candidate_quote!=official_quote:counts['quote_diff']+=1;continue
 obj=re.sub(r'\s*\((?:trước sắp xếp|huyện|thành phố|thị xã).*$', '', x['object'],flags=re.I)
 if norm(obj) not in official_quote:
  t=triage.get((q['resolution'],q['clause']),{}); names=[re.sub(r'\s*\((?:huyện|thành phố|thị xã).*$', '', z['object'],flags=re.I) for z in t.get('expected_scopes',[])]
  if t.get('status')!='TEXT_NAMES_MATCH_REVIEW_SCOPE' or sum(norm(obj)==norm(z) for z in names)!=1:counts['object_not_in_quote']+=1;continue
 result.append({'fact_id':x['fact_id'],'resolution':q['resolution'],'clause':q['clause'],'old_label_source':None,'new_label_source':'official_doc','doc_url':x['doc_url'],'source_quote':q['source_quote'],'evidence':'candidate quote matches clause reconciliation under Unicode, punctuation and whitespace normalization; linked government source','status':'OFFICIAL_DOCUMENT_PROVENANCE_CONFIRMED_IDENTITY_PENDING'})
assert len(batch)==len(f)-len(prev) and len({x['fact_id'] for x in result})==len(result)
(w/'provenance_preview.json').write_text(json.dumps({'candidate_ids':[x['fact_id'] for x in batch],'confirmed':result,'unresolved_reasons':dict(counts)},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'unmapped_attempted':len(batch),'confirmed_official_provenance':len(result),'reasons':dict(counts)},ensure_ascii=False))
