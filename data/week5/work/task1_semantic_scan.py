import re,json,unicodedata,collections
from pathlib import Path
P=Path('data/week5/work/source1_batch_stage_20261213_v2')
flags=[json.loads(x) for x in (P/'unmatched_1354_source_review_20261213.jsonl').read_text(encoding='utf8').splitlines()]
facts=[json.loads(x) for x in (P/'working_candidate_facts.jsonl').read_text(encoding='utf8').splitlines()]
def n(s):
 s=unicodedata.normalize('NFC',str(s or '')).casefold().replace('hoà','hòa').replace('hoá','hóa').replace('thuỷ','thủy').replace('thuỵ','thụy')
 return ' '.join(s.split())
def base(s):
 s=re.sub(r'\s*\(trước sắp xếp; cần định danh\)\s*$','',s or '',flags=re.I)
 s=re.sub(r'\s*\([^)]*(?:mới 2025|sau sắp xếp)[^)]*\)\s*$','',s,flags=re.I)
 return n(s)
idx=collections.defaultdict(list);names=collections.defaultdict(list)
for f in facts:
 if '1' not in str(f.get('source_id','')).split('|') or n(f.get('relation'))!='hình thành từ':continue
 sub=base(f.get('subject'));obj=base(f.get('object'));names[(sub,obj)].append(f)
 pr=f.get('provenance') or []
 origins=set()
 for p in pr:
  res=str(p.get('resolution') or '');cl=p.get('source_clause') or p.get('clause')
  if res.isdigit() and str(cl).isdigit():origins.add((res,int(cl)))
 mm=re.match(r'^(?:S1-)?(16\d\d)-(?:1-)?(\d{3})(?:-|$)',f['fact_id'],re.I)
 if mm:origins.add((mm[1],int(mm[2])))
 for key in origins:idx[(key[0],key[1],sub,obj)].append(f['fact_id'])
out=[];co=collections.Counter()
for x in flags:
 y=dict(x); key=(str(x['resolution']),int(x['clause']),base(x['subject_candidate']),base(x['object_candidate']))
 same=idx.get(key,[]); anym=names.get(key[2:],[])
 if x['status']=='EXISTING_RELATION_SOURCE_CLAUSE_CONFIRMED':status='MATCHED_EXISTING';e=x['matching_ids']
 elif same:status='SAME_CLAUSE_NAME_NEEDS_SCOPE_REVIEW';e=same
 elif anym:status='SAME_NAME_ELSEWHERE_UNRESOLVED';e=[f['fact_id'] for f in anym]
 else:status='NO_SAME_NAME_IN_CANDIDATE';e=[]
 co[status]+=1;y['scan_status']=status;y['scan_matching_ids']=e;out.append(y)
q=Path('data/week5/work/task1_semantic_scan_20261213');q.mkdir(parents=True,exist_ok=True)
(q/'all_flags_scan.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8')
print('rows',len(out),'statuses',dict(co))
for x in out:
 if x['scan_status']=='SAME_CLAUSE_NAME_NEEDS_SCOPE_REVIEW':print(x['resolution'],x['clause'],x['subject_candidate'],x['object_candidate'],x['scope_candidate'],x['scan_matching_ids'][:3])
