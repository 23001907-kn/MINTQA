import json, random, hashlib, re
from pathlib import Path
from collections import defaultdict
R=Path(__file__).resolve().parents[1]
O=R/'data/week5/runs/prompt07a_20261209'
D=R/'data/week5/runs/prompt07b_20261209'
def read(p):return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines() if x.strip()]
def save(p,rs):p.write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in rs),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s):return re.sub(r'\s+',' ',s or '').strip().replace(' .','.')
def key(e):
 f=e['fact']; return (f['subject'],f['relation'],f['object'])
def clause(i):
 m=re.match(r'^(\d{4}-\d-\d{3})-',i);return m.group(1) if m else None
def main():
 D.mkdir(exist_ok=False)
 base=read(O/'universe_1.jsonl')
 groups=defaultdict(list)
 for e in base:groups[key(e)].append(e)
 pairs=[]
 for g in groups.values():
  if len(g)!=2:continue
  a,b=g
  if not clause(a['fact_id']) or clause(a['fact_id'])!=clause(b['fact_id']):continue
  if not (('auto' in a['fact_id'] and 'manual' in b['fact_id']) or ('auto' in b['fact_id'] and 'manual' in a['fact_id'])):continue
  if a['fact'].get('doc_url')!=b['fact'].get('doc_url'):continue
  if norm(a['fact'].get('quote'))!=norm(b['fact'].get('quote')):continue
  pairs.append((a,b))
 removed=set(); aliases={}
 for a,b in pairs:
  auto=a if 'auto' in a['fact_id'] else b
  manual=b if auto is a else a
  removed.add(auto['fact_id'])
  aliases[manual['fact_id']]=auto
 universe=[]
 for e in base:
  if e['fact_id'] in removed:continue
  if e['fact_id'] in aliases:
   alt=aliases[e['fact_id']]
   e['input_files']=list(dict.fromkeys(e['input_files']+alt['input_files']))
   e['duplicate_ids']=[alt['fact_id']]
   e['alternate_fact_provenance']=[alt['fact']]
  universe.append(e)
 universe.sort(key=lambda x:x['fact_id'])
 save(D/'universe_1_v2.jsonl',universe)
 save(D/'duplicate_confirmed.jsonl',[{'kept_id':k,'merged_id':v['fact_id'],'reason':'same resolution/clause, same subject/relation/object and source quote'} for k,v in aliases.items()])
 new=random.Random(20261204).sample(universe,min(30,len(universe)))
 old=read(O/'sample_1.jsonl')
 save(D/'sample_1_v2.jsonl',[{'fact_id':e['fact_id'],'source_id':'1','fact':dict(e['fact'],in_sample=True),'check_status':'not_started'} for e in sorted(new,key=lambda x:x['fact_id'])])
 changes={'old_ids':sorted(x['fact_id'] for x in old),'new_ids':sorted(x['fact_id'] for x in new),'reason':'nine same-clause duplicate pairs merged','seed':20261204}
 (D/'sample_change.json').write_text(json.dumps(changes,indent=2)+'\n',encoding='utf-8')
 for sid in '2345':save(D/('sample_'+sid+'.jsonl'),read(O/('sample_'+sid+'.jsonl')))
 hashes={str(p.relative_to(R)):sha(p) for p in [O/'universe_1.jsonl',O/'manifest.json',*(O/('sample_'+s+'.jsonl') for s in '12345')]}
 m={'status':'PARTIAL','n_original':len(base),'duplicate_pairs':len(pairs),'n_new':len(universe),'universe_1_v2_sha256':sha(D/'universe_1_v2.jsonl'),'seed':20261204,'input_sha256':hashes,'limitations':'Other unresolved possible duplicate pairs not exhaustively reviewed.'}
 (D/'manifest.json').write_text(json.dumps(m,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(m,indent=2))
if __name__=='__main__':main()
