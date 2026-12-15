"""Resolve a conservative five-record subset and reject cross-resolution name suggestions."""
import collections,hashlib,json,pathlib,re,unicodedata
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2')
rows=[json.loads(s) for s in (P/'unmatched_1354_normalized_review.jsonl').read_text(encoding='utf8').splitlines()]
facts={x['fact_id']:x for x in map(json.loads,(P/'working_candidate_facts.jsonl').read_text(encoding='utf8').splitlines())}
allowed={'S1-1656-099-origin-1','S1-1659-063-origin-2','S1-1673-055-origin-3','S1-1674-103-origin-2','S1-1674-107-origin-3'}
def norm(s):return ''.join(c for c in unicodedata.normalize('NFD',s.casefold()) if unicodedata.category(c)!='Mn').replace('\u0111','d')
out=[];counts=collections.Counter()
for x in rows:
 x=dict(x);status=x['status']
 if status=='NORMALIZED_NAME_IN_CLAUSE_REVIEW':
  assert len(x['matching_ids'])==1 and x['matching_ids'][0] in allowed and x['scope_candidate']=='whole'
  f=facts[x['matching_ids'][0]];m=re.match(r'S1-(\d+)-(\d+)-',f['fact_id']);assert m and m[1]==x['resolution'] and int(m[2])==int(x['clause'])
  assert norm(x['object_candidate'])==norm(f['object'].split(' (')[0]) and norm(x['subject_candidate'])==norm(f['subject'].split(' (')[0])
  assert norm(x['object_candidate'].split(' ',1)[1]) in norm(x['official_clause_text'])
  x['status']='EXISTING_RELATION_SOURCE_CLAUSE_CONFIRMED';x['review_note']='Same subject, old-unit type/name and full-area scope in the same official clause; orthographic tone placement differs. Does not verify QID or New label.'
 elif status=='NORMALIZED_NAME_SUBJECT_OTHER_ID_REVIEW':
  assert all(not k.startswith('S1-'+x['resolution']+'-') for k in x['matching_ids'])
  x['status']='CROSS_RESOLUTION_NAME_COLLISION_STILL_UNRESOLVED';x['review_note']='Name suggestion points to different resolution; do not deduplicate or assert local relation.'
 else:x['status']='NO_NORMALIZED_NAME_MATCH_STILL_UNRESOLVED'
 counts[x['status']]+=1;out.append(x)
assert len(out)==1354 and counts['EXISTING_RELATION_SOURCE_CLAUSE_CONFIRMED']==5 and counts['CROSS_RESOLUTION_NAME_COLLISION_STILL_UNRESOLVED']==26
path=P/'unmatched_1354_source_review_20261213.jsonl'
with path.open('x',encoding='utf8',newline='\n') as f:
 for x in out:f.write(json.dumps(x,ensure_ascii=False)+'\n')
print(json.dumps({'rows':len(out),'counts':dict(counts),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}))