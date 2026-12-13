import hashlib, json, random
from collections import Counter
from pathlib import Path
R=Path(__file__).resolve().parents[1]
D=R/'data/week5/runs/prompt07a_20261209'
S=R/'data/week5/runs'
SEED=20261204
FILES={
 '1':['prompt02a_20261208/source1_candidates.jsonl','prompt02a2_20261208/new_facts.jsonl','prompt02a3_20261208/new_facts.jsonl','prompt02a4_20261208/source_checked_candidates.jsonl','prompt02a4b_20261208/automated_candidates_after.jsonl','prompt02a4b_20261208/source_checked_candidates.jsonl','prompt02a4c_20261208/new_facts.jsonl','prompt02a4c_20261208/hanoi_facts.jsonl','prompt02a4c_20261208/additional_facts.jsonl'],
 '2':['prompt03a_20261208/formation_facts.jsonl','prompt03c2_20261208/updated_candidate_review.jsonl'],
 '3':['prompt04d_20261209/facts_corrected.jsonl'],
 '4':['prompt05b_20261209/facts.jsonl'],
 '5':['prompt06a_20261209/fact_review.jsonl']}
def read(path):
 with path.open(encoding='utf-8') as f:
  return [json.loads(x) for x in f if x.strip()]
def write(path,rows):
 with path.open('x',encoding='utf-8',newline='\n') as f:
  for row in rows:f.write(json.dumps(row,ensure_ascii=False,sort_keys=True)+'\n')
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def valid(r):
 return all(isinstance(r.get(k),str) and r[k].strip() for k in ('fact_id','subject','relation','object')) and r.get('label') in ('New','Updated','KG-new')
def main():
 D.mkdir(exist_ok=False)
 universes={}; report=[]; allhash={}
 for sid,paths in FILES.items():
  candidates=[]; excluded=0
  for rel in paths:
   p=S/rel; allhash[str(p.relative_to(R))]=digest(p)
   for row in read(p):
    if valid(row): candidates.append((rel,row))
    else: excluded+=1
  byid={}
  for rel,row in candidates:
   fid=row['fact_id']
   if fid in byid:
    existing=byid[fid]
    for k in ('subject','relation','object','label'):
     if existing['fact'].get(k)!=row.get(k):existing['conflict']=True
    existing['files'].append(rel)
   else:byid[fid]={'fact':row,'files':[rel],'conflict':False}
  entries=[]
  for fid,x in sorted(byid.items()):
   entries.append({'fact_id':fid,'source_attribution':sid,'fact':x['fact'],'input_files':x['files'],'id_content_conflict':x['conflict']})
  up=D/('universe_'+sid+'.jsonl');write(up,entries)
  universes[sid]=entries
  counts=Counter(e['fact']['label'] for e in entries)
  report.append({'source_id':sid,'universe_count_raw':len(candidates),'universe_count_safe_dedup':len(entries),'universe_count_new':counts['New'],'universe_count_updated':counts['Updated'],'universe_count_other':counts['KG-new'],'excluded_invalid_in_selected_files':excluded,'possible_duplicate_count':None,'same_id_conflicts':sum(x['id_content_conflict'] for x in entries),'universe_sha256':digest(up)})
  n=min(30,len(entries))
  # Independent RNG per source, each with the requested seed, after stable sorting.
  selected=random.Random(SEED).sample(entries,n)
  selected=sorted(selected,key=lambda x:x['fact_id'])
  samples=[]
  for e in selected:
   fact=dict(e['fact']);fact['in_sample']=True
   samples.append({'source_id':sid,'fact_id':e['fact_id'],'fact':fact,'check_status':'not_started'})
  write(D/('sample_'+sid+'.jsonl'),samples)
 (D/'universe_statistics.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (D/'manifest.json').write_text(json.dumps({'status':'PARTIAL','seed':SEED,'algorithm':'Python random.Random(seed).sample; fresh RNG per source, stable sorted IDs','input_sha256':allhash,'limitations':'ID dedup only; potential semantic duplicates and full scope review unresolved; sample not manually checked.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__':main()
