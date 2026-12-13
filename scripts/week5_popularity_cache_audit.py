"""Count statement candidates available in existing T1 cache, without validation."""
import collections,csv,json
from pathlib import Path
p=Path('data/week34_vietnam'); rows=list(csv.DictReader((p/'sample_1000.csv').open(encoding='utf-8-sig')))
entities={}
for f in (p/'popularity_raw').glob('entities_*.json'): entities.update(json.loads(f.read_text(encoding='utf8')).get('entities',{}))
props=['P131','P36','P6','P488','P169','P286','P35','P39','P57','P50','P159','P19','P20','P17','P27','P495']; counts=collections.Counter(); missing=0
for row in rows:
 try: ent=json.loads(json.loads((p/'t1_audit'/('wd_'+row['qid']+'.json')).read_text(encoding='utf8'))['query']['pages'][0]['revisions'][0]['slots']['main']['content'])
 except (OSError,KeyError,IndexError,ValueError): missing+=1; continue
 claims=ent.get('claims') or {}
 if not isinstance(claims,dict): continue
 for pid in props:
  for claim in claims.get(pid,[]):
   dv=claim.get('mainsnak',{}).get('datavalue',{}); value=dv.get('value',{}); oid=value.get('id') if dv.get('type')=='wikibase-entityid' and isinstance(value,dict) else None
   if oid and claim.get('rank')!='deprecated' and entities.get(oid,{}).get('labels',{}).get('vi',{}).get('value'): counts[pid]+=1
summary={'count_by_property':{k:counts[k] for k in props},'non_restricted':sum(v for k,v in counts.items() if k not in ('P17','P27','P495')),'subjects_without_snapshot':missing,'note':'Current cached Vietnamese label for object; candidates not independently verified; duplicates and temporal qualifiers not filtered.'}
out=Path('data/week5/work/popularity_cache_audit.json');out.write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(summary,ensure_ascii=False),flush=True)
