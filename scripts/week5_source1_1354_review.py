"""Reconcile all unmatched flags; name-normalized hits are review signals, not dedup."""
import collections, hashlib, json, pathlib, re, unicodedata
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2')
def read(name):
 return [json.loads(s) for s in (P/name).read_text(encoding='utf8').splitlines() if s.strip()]
def norm(s):
 s=' '.join(unicodedata.normalize('NFC',s or '').casefold().split())
 return ''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn').replace('\u0111','d')
def name(s):
 return norm(re.sub(r'\s*\(tr\u01b0\u1edbc s\u1eafp x\u1ebfp;.*$','',s or '',flags=re.I))
flags=read('potential_missing_names_reconciled.jsonl');current=read('legacy_1622_reconciled_current.jsonl');facts=read('working_candidate_facts.jsonl')
assert len(flags)==len(current)==1622
by_clause=collections.defaultdict(list);by_subject=collections.defaultdict(list)
for r in facts:
 if str(r.get('source_id'))!='1' or r.get('relation')!='h\u00ecnh th\u00e0nh t\u1eeb':continue
 m=re.match(r'^(?:S1-)?(16\d\d)-(?:1-)?(\d{3})(?:-|$)',r['fact_id'],re.I)
 if m:by_clause[(m[1],int(m[2]),name(r.get('object')))].append(r['fact_id'])
 by_subject[(norm((r.get('subject') or '').split(' (')[0]),name(r.get('object')))].append(r['fact_id'])
out=[];counts=collections.Counter()
for old,c in zip(flags,current):
 assert (old['resolution'],int(old['clause']),old['object_candidate'])==(c['resolution'],int(c['clause']),c['object_candidate'])
 if c['status']!='NO_MATCH_IN_LINKED_CLAUSE_REVIEW':continue
 clause=by_clause.get((old['resolution'],int(old['clause']),name(old['object_candidate'])),[])
 subject=by_subject.get((norm(old['subject_candidate']),name(old['object_candidate'])),[])
 if clause:status='NORMALIZED_NAME_IN_CLAUSE_REVIEW';matches=clause
 elif subject:status='NORMALIZED_NAME_SUBJECT_OTHER_ID_REVIEW';matches=subject
 else:status='NO_NORMALIZED_NAME_MATCH_REQUIRES_EXTRACTION_REVIEW';matches=[]
 counts[status]+=1
 out.append({'resolution':old['resolution'],'clause':old['clause'],'subject_candidate':old['subject_candidate'],'object_candidate':old['object_candidate'],'scope_candidate':old['scope_candidate'],'status':status,'matching_ids':matches,'official_gazette_file':old['official_gazette_file'],'official_gazette_pdf_sha256':old['official_gazette_pdf_sha256'],'official_clause_text':old['official_clause_text'],'caveat':'Accent-insensitive name matches are not identity, scope, legal equivalence or semantic dedup proof.'})
assert len(out)==1354
path=P/'unmatched_1354_normalized_review.jsonl'
with path.open('x',encoding='utf8',newline='\n') as f:
 for r in out:f.write(json.dumps(r,ensure_ascii=False)+'\n')
print(json.dumps({'rows':len(out),'statuses':dict(counts),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()},ensure_ascii=False))