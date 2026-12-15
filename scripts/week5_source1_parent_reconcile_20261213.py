"""Reconcile parent triples against Gazette clauses for each of 34 resolutions.

Name matching is a review tool, not legal identity, T1 Wikidata or overall source completeness.
"""
import collections,hashlib,json,pathlib,re,unicodedata
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2')
def rd(n):return [json.loads(s) for s in (P/n).read_text(encoding='utf8').splitlines() if s.strip()]
def norm(x):return ' '.join(unicodedata.normalize('NFC',x or '').casefold().split())
def loose(x):return ''.join(c for c in unicodedata.normalize('NFD',norm(x)) if unicodedata.category(c)!='Mn').replace('\u0111','d')
def subj(x):return (x or '').split(' (')[0].strip()
clauses=rd('gazette_clause_comparison_v3.jsonl');facts=rd('working_candidate_facts.jsonl');by=collections.defaultdict(list);summary={}
for r in clauses:
 if r['status']=='EXTRA_OFFICIAL_CLAUSE':
  text=' '.join((r['official_clause_text'] or '').split())
  m=re.search(r'^Sau khi s\u1eafp x\u1ebfp,\s*(?:t\u1ec9nh|th\u00e0nh ph\u1ed1)\s+(.+?)\s+c\u00f3\s+\d+\s+\u0111\u01a1n v\u1ecb',text,re.I)
  summary[r['resolution']]=m.group(1).strip() if m else None
for r in facts:
 if str(r.get('source_id'))!='1' or r.get('relation')!='thu\u1ed9c c\u1ea5p t\u1ec9nh' or r.get('label')!='New':continue
 m=re.match(r'^(?:S1-)?(16\d\d)-(?:1-)?(\d{3})-parent(?:-|$)',r['fact_id'],re.I)
 if m:by[(m[1],int(m[2]))].append(r)
outputs=[];res=collections.defaultdict(collections.Counter)
for r in clauses:
 if r['status']=='EXTRA_OFFICIAL_CLAUSE':continue
 n=r['resolution'];k=int(r['clause']);text=' '.join((r.get('official_clause_text') or '').split());parent=by[(n,k)]
 hit=re.search(r'th\u00e0nh\s+(x\u00e3|ph\u01b0\u1eddng|\u0111\u1eb7c khu)\s+(?:m\u1edbi\s+)?c\u00f3\s+t\u00ean\s+g\u1ecdi\s+l\u00e0\s+(x\u00e3|ph\u01b0\u1eddng|\u0111\u1eb7c khu)\s+([^.,;]+)',text,re.I)
 unit=(hit.group(2)+' '+hit.group(3).strip()) if hit and hit.group(1).casefold()==hit.group(2).casefold() else None
 kind=hit.group(2).casefold() if unit else None
 if r['status']=='KNOWN_SOURCE_CONFLICT':status='SOURCE_CONFLICT_REVIEW'
 elif not unit:status='NOT_PARSED_CREATION_REVIEW'
 elif kind=='\u0111\u1eb7c khu':status='SPECIAL_DISTRICT_SCOPE_REVIEW'
 elif len(parent)==0:status='NO_PARENT_ID_LINK_REVIEW'
 elif len(parent)>1:status='MULTIPLE_PARENT_ID_REVIEW'
 elif loose(subj(parent[0].get('subject')))!=loose(unit):status='SUBJECT_MISMATCH_REVIEW'
 elif not summary.get(n):status='PROVINCE_NAME_UNAVAILABLE_REVIEW'
 elif loose(re.sub(r'^(?:t\u1ec9nh|th\u00e0nh ph\u1ed1)\s+','',parent[0].get('object') or '',flags=re.I))!=loose(summary[n]):status='PROVINCE_MISMATCH_REVIEW'
 else:status='NAME_AND_CLAUSE_MATCH_IDENTITY_PENDING'
 res[n]['clauses']+=1;res[n][status]+=1
 outputs.append({'resolution':n,'clause':k,'gazette_status':r['status'],'gazette_file':r['official_gazette_file'],'gazette_sha256':r['official_gazette_pdf_sha256'],'source_text':text,'expected_new_unit':unit,'expected_province_from_summary':summary.get(n),'candidate_ids':[x['fact_id'] for x in parent],'candidate_triples':[{'subject':x.get('subject'),'relation':x.get('relation'),'object':x.get('object')} for x in parent],'status':status,'caveat':'Automated name and clause alignment only; legal entity identity, signed PDF discrepancy, time, dedup and full extraction remain unverified.'})
assert len(res)==34 and len(outputs)==3194
out=P/'parent_34_resolution_reconciliation_20261213_v3.jsonl'
with out.open('x',encoding='utf8',newline='\n') as f:
 for x in outputs:f.write(json.dumps(x,ensure_ascii=False)+'\n')
print(json.dumps({'clauses':len(outputs),'resolutions':len(res),'statuses':dict(collections.Counter(x['status'] for x in outputs)),'sha256':hashlib.sha256(out.read_bytes()).hexdigest()},ensure_ascii=False))