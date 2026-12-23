"""Two historical pages exceed threshold using only long cleaned prose lines."""
import json,pathlib,sys,collections
sys.path.insert(0,str(pathlib.Path.cwd()));from src.week5_popularity_11c import clean
W=pathlib.Path('data/week5');P=W/'delivery_current/popularity_results.jsonl';O=W/'work/closure_20261216';rows=[json.loads(s) for s in P.read_text(encoding='utf8').splitlines()];evidence={}
for name,qid in [('batch_004','Q1033935'),('batch_009','Q10369782')]:
 p=W/'work/task3_t1_bot_individual_20261213'/(name+'.json');d=json.loads(p.read_text(encoding='utf8'));assert d['status']==200;s=next(x for x in d['subjects'] if x['qid']==qid);page=next(x for x in d['response']['query']['pages'] if x['title']==s['title']);assert page['ns']==0;rev=page['revisions'][0];assert rev['timestamp']<='2024-12-31T16:59:59Z';text,_=clean(rev['slots']['main']['content']);lines=[x.strip() for x in text.splitlines() if len(x.strip())>=50];n=sum(map(len,lines));assert n>=1500
 evidence[qid]={'reason':'A subset of cleaned historical prose lines alone has at least 1500 characters; the short-text condition is false.','conservative_cleaned_length':n,'revision_id':rev['revid'],'timestamp':rev['timestamp'],'pageid':page['pageid'],'url':d['url'],'raw_response':str(p),'method':'Remove templates, references and other non-prose using clean; count only lines of at least 50 characters, excluding line breaks; retain internal spaces.'}
changed=[]
for r in rows:
 if r['subject_qid'] in evidence and r['bot_stub']=='unknown':
  r['bot_stub']='false';r['bot_stub_missing_reason']=None;r['bot_stub_evidence']=evidence[r['subject_qid']]
  if isinstance(r.get('missing_reasons'),dict):r['missing_reasons'].pop('bot_stub',None)
  changed.append(r['fact_id'])
assert changed and len(rows)==1000
(O/'bot_long_lines_evidence.json').write_text(json.dumps({'evidence':evidence,'changed_fact_ids':changed},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
P.write_text(''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in rows),encoding='utf8')
subjects={r['subject_qid']:r['bot_stub'] for r in rows};print('changed facts',len(changed),'subject status',collections.Counter(subjects.values()),'facts',collections.Counter(r['bot_stub'] for r in rows))
