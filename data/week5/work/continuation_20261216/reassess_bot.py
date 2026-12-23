"""Reassess two cached historical revisions using a conservative lower bound."""
import json,pathlib,sys,collections
sys.path.insert(0,str(pathlib.Path.cwd()))
from src.week5_popularity_11c import clean
W=pathlib.Path('data/week5'); P=W/'delivery_current/popularity_results.jsonl'; O=W/'work/continuation_20261216'; cache=W/'work/task3_t1_bot_individual_20261213'
rows=[json.loads(s) for s in P.read_text(encoding='utf8').splitlines()]; records={}
for name,q in [('batch_008','Q1033985'),('serial_021','Q10731138')]:
 path=cache/(name+'.json'); d=json.loads(path.read_text(encoding='utf8')); assert d['status']==200
 subject=next(x for x in d['subjects'] if x['qid']==q); page=next(x for x in d['response']['query']['pages'] if x['title']==subject['title']); assert page['ns']==0
 rev=page['revisions'][0]; assert rev['timestamp']<='2024-12-31T16:59:59Z'
 text,_=clean(rev['slots']['main']['content']); nonspace=len(''.join(text.split())); assert nonspace>=1500
 records[q]={'reason':'Historical cleaned prose exceeds 1500 even after removing all whitespace; creator status not inferred.','conservative_nonwhitespace_characters':nonspace,'revision_id':rev['revid'],'timestamp':rev['timestamp'],'pageid':page['pageid'],'url':d['url'],'raw_response':str(path),'method':'week5_popularity_11c.clean, then exclude all whitespace from count; historical revision at or before T1'}
changed=[]
for r in rows:
 if r['subject_qid'] in records and r['bot_stub']=='unknown':
  r['bot_stub']='false';r['bot_stub_missing_reason']=None;r['bot_stub_evidence']=records[r['subject_qid']]
  if isinstance(r.get('missing_reasons'),dict):r['missing_reasons'].pop('bot_stub',None)
  changed.append(r['fact_id'])
assert len(changed)>0 and len(rows)==1000
(O/'bot_reassessment.json').write_text(json.dumps({'evidence':records,'changed_fact_ids':changed},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
P.write_text(''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in rows),encoding='utf8')
print('changed',len(changed),'subjects',len(records),collections.Counter({q:next(r['bot_stub'] for r in rows if r['subject_qid']==q) for q in records}.values()))
