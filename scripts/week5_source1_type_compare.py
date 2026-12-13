"""Locate type disagreements between Gazette parser and linked existing candidate; review only."""
import pathlib,json,re,collections,unicodedata
from scripts.week5_source1_parser_experimental import parse,norm
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2');B=pathlib.Path('data/week5/runs/week5_completion_20261213/candidate_facts.jsonl')
def read(p):return (json.loads(x) for x in p.read_text(encoding='utf8').splitlines())
by=collections.defaultdict(list)
for x in read(B):
 if x.get('source_id')!='1' or x.get('relation')!='hình thành từ':continue
 m=re.match(r'^(?:S1-)?(16\d\d)-(?:1-)?(\d{3})(?:-|$)',x['fact_id'],re.I)
 if m:by[(m[1],int(m[2]))].append(x)
def canon(s):
 s=norm(s).casefold();s=re.sub(r'\s*\(trước sắp xếp;.*$','',s);m=re.match(r'^(thị trấn|phường|xã)\s+(.+)$',s)
 if not m:return None,None
 return m[1],re.sub(r'\s*\([^)]*\)','',m[2]).strip()
out=[]
for r in read(P/'gazette_clause_comparison_v3.jsonl'):
 if r['status'] in ('EXTRA_OFFICIAL_CLAUSE','KNOWN_SOURCE_CONFLICT'):continue
 for pred in parse(r.get('official_clause_text') or '') or []:
  typ,name=canon(pred['object']); olds=[]
  for c in by[(r['resolution'],r['clause'])]:
   t,n=canon(c.get('object') or '')
   if name and name==n:olds.append((t,c))
  if olds and not any(t==typ for t,c in olds):
   for t,c in olds:out.append({'resolution':r['resolution'],'clause':r['clause'],'fact_id':c['fact_id'],'existing_object':c['object'],'official_parser_object':pred['object'],'scope':pred['scope'],'gazette_pdf':r['official_gazette_file'],'official_clause_text':r['official_clause_text'],'status':'TYPE_MISMATCH_REVIEW','caveat':'Automatic parser proposal; both old and new type and entity identity require evidence.'})
(P/'source1_type_disagreements_review.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8')
print('type_disagreements',len(out),'clauses',len({(x['resolution'],x['clause']) for x in out}))
for x in out[:15]:print(x['fact_id'],x['existing_object'],'->',x['official_parser_object'])