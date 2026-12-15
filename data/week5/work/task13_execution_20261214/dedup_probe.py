import json,re,collections,unicodedata,difflib
W='data/week5/';all=[json.loads(s) for s in open(W+'delivery_current/candidate_facts_20_fields.jsonl',encoding='utf8')]; new=[json.loads(s) for s in open(W+'work/task13_execution_20261214/new_candidates.jsonl',encoding='utf8')]; ids={r['fact_id'] for r in new};prev=[x for x in all if x['fact_id'] not in ids and str(x['source_id'])=='1' and x['relation']=='hình thành từ']
def norm(s):
 s=re.sub(r'\s*\([^)]*\)','',s or '').casefold();s=unicodedata.normalize('NFD',s);s=''.join(c for c in s if unicodedata.category(c)!='Mn').replace('đ','d');return ' '.join(re.sub(r'[^a-z0-9]+',' ',s).split())
g=collections.defaultdict(list)
for x in prev:g[norm(x['subject'])].append(x)
c=collections.Counter(); ex=[]
for x in new:
 neighbors=g[norm(x['subject'])];c['candidate']+=1;c['subject_hits']+=bool(neighbors);c['rows_subject_hits']+=len(neighbors)
 for y in neighbors:
  ratio=difflib.SequenceMatcher(None,norm(x['object']),norm(y['object'])).ratio()
  if ratio>=.75: c['near_object_pair']+=1; ex.append((x['fact_id'],x['object'],y['fact_id'],y['object'],ratio,y['doc_url']))
print(c);print('example',ex[:40]);print('subjects',len(g),'prev',len(prev))
