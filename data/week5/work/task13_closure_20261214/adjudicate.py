import json,re,pathlib,collections,unicodedata,hashlib,difflib
W=pathlib.Path('data/week5');O=W/'work/task13_closure_20261214';E=W/'work/task13_execution_20261214'
read=lambda p:[json.loads(s) for s in p.read_text(encoding='utf8').splitlines() if s]
facts=read(W/'delivery_current/candidate_facts_20_fields.jsonl');new=read(E/'new_candidates.jsonl');evidence=read(E/'evidence.jsonl');ids={x['fact_id'] for x in new};ev={x['fact_id']:x for x in evidence}
assert len(new)==len(ids)==len(ev)==146
prev=[x for x in facts if x['fact_id'] not in ids and str(x['source_id'])=='1' and x['relation']=='hình thành từ']
def norm(s):
 s=re.sub(r'\s*\([^)]*\)','',s or '').casefold();s=unicodedata.normalize('NFD',s);return ' '.join(re.sub(r'[^a-z0-9]+',' ',''.join(c for c in s if unicodedata.category(c)!='Mn').replace('đ','d')).split())
def resolution(r):
 id=r['fact_id'];m=re.search(r'(?<!\d)(16(?:5[4-9]|[6-7]\d|8[0-7]))(?!\d)',id)
 u=re.search(r'(?<!\d)(16(?:5[4-9]|[6-7]\d|8[0-7]))(?!\d)',r.get('doc_url') or '')
 return m.group(1) if m else (u.group(1) if u else None)
assert all(resolution(x) for x in prev)
old1656=[x for x in prev if resolution(x)=='1656'];index=collections.defaultdict(list);near_subjects=collections.defaultdict(list)
for y in prev:
 index[(resolution(y),norm(y['subject']))].append(y);near_subjects[norm(y['subject'])].append(y)
canonical=set();results=[]
for x in new:
 e=ev[x['fact_id']];clause=e['clause'];assert e['resolution']=='1656/NQ-UBTVQH15' and x['relation']=='hình thành từ' and e['quote']==x['quote'] and x['check_result']=='UNVERIFIED'
 key=('1656',clause,norm(x['object']));assert key not in canonical;canonical.add(key)
 parent=next(y for y in facts if y['fact_id']==f'S1-1656-{clause:03d}-parent')
 assert parent['subject']==x['subject'] and norm(x['subject']).startswith('phuong ')
 same_legal=index[('1656',norm(x['subject']))]; same_label=near_subjects[norm(x['subject'])]
 potential=[y for y in same_legal if difflib.SequenceMatcher(None,norm(y['object']),norm(x['object'])).ratio()>=.72]
 # Canonical source/subject identity is resolution + Article 1 clause. Same-name subjects in other provinces are legally distinct.
 same_clause=[]
 for y in old1656:
  m=re.search(r'(?:S1-)?1656-(?:1-)?(\d{3})',y['fact_id'])
  if not m: same_clause.append(y['fact_id'])
  elif int(m.group(1))==clause:same_clause.append(y['fact_id'])
 verdict='NEW_UNIQUE' if not same_legal and not same_clause else 'UNRESOLVED'
 results.append({'fact_id':x['fact_id'],'classification':verdict,'scope':'source1_candidate_universe_before_20261214; not C1-C5; not cross-source','canonical_subject':f'NQ-1656/article-1/clause-{clause:03d}', 'canonical_object_label':x['object'],'relation':x['relation'],'contribution_scope':e['scope'],'quote':e['quote'],'signed_pdf':e['signed_pdf'],'signed_pdf_pages':e['signed_pdf_pages'],'signed_pdf_sha256':e['signed_pdf_sha256'],'previous_source1_origin_rows_checked':len(prev),'same_resolution_origin_rows_checked':len(old1656),'same_resolution_subject_matches':[y['fact_id'] for y in same_legal],'same_clause_possible_matches':same_clause,'same_name_other_resolutions':[{'fact_id':y['fact_id'],'resolution':resolution(y),'subject':y['subject']} for y in same_label if resolution(y)!='1656'],'proviso':'Unique trong tập nguồn 1 đã đối chiếu theo nghị quyết và khoản; chưa xác minh QID, Wikidata T1 hay trùng liên nguồn.'})
assert len(results)==146
(O/'adjudication_146.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in results),encoding='utf8')
print('previous',len(prev),'same resolution',len(old1656),'verdict',dict(collections.Counter(x['classification'] for x in results)),'same name other province',sum(bool(x['same_name_other_resolutions']) for x in results))
