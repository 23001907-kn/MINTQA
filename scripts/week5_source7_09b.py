import json,pathlib,hashlib,re,collections,argparse
parser=argparse.ArgumentParser()
parser.add_argument('--output',default='data/week5/runs/prompt09b_20261209')
args=parser.parse_args()
base=pathlib.Path('data/week5/runs'); old=base/'prompt09a_20261209'; out=pathlib.Path(args.output)
out.mkdir(exist_ok=False)
logs=[json.loads(x) for x in (old/'api_fetch/logs.jsonl').read_text(encoding='utf8').splitlines()]
p1={x.get('pageid'):x for x in map(json.loads,(old/'page_fetch/pages.jsonl').read_text(encoding='utf8').splitlines())}
p1.update({x.get('pageid'):x for x in map(json.loads,(old/'page_fetch_full/pages.jsonl').read_text(encoding='utf8').splitlines())})
old_review=[json.loads(x) for x in (old/'review_partial/classification.jsonl').read_text(encoding='utf8').splitlines()]
old_ids={x['pageid'] for x in old_review if x.get('review')}
assert len(logs)==800 and len(set(x['logid'] for x in logs))==800 and len(old_ids)==5
def category(title):
 t=title.casefold()
 if any(t.startswith(x) for x in ['gi\u1ea3i th\u01b0\u1edfng','hu\u00e2n ch\u01b0\u01a1ng','huy ch\u01b0\u01a1ng','l\u1ec5 trao gi\u1ea3i']):return 'award_candidate','title: award indicator'
 if any(t.startswith(x) for x in ['c\u1ea7u ','ga ','n\u00fat giao','l\u0103ng ','nh\u00e0 ga','s\u00e2n v\u1eadn \u0111\u1ed9ng','c\u1ea3ng ','c\u00f4ng tr\u00ecnh']):return 'construction_candidate','title: built structure indicator'
 if any(t.startswith(x) for x in ['\u0111\u1ea1i h\u1ecdc ','tr\u01b0\u1eddng \u0111\u1ea1i h\u1ecdc','trung t\u00e2m ','c\u00f4ng ty ','t\u1eadp \u0111o\u00e0n ','b\u1ed9 t\u01b0 l\u1ec7nh','\u0111\u00e0i ph\u00e1t thanh','b\u1ec7nh vi\u1ec7n ','c\u00e2u l\u1ea1c b\u1ed9 ','clb ']):return 'organization_candidate','title: organization indicator'
 if any(x in t for x in ['gi\u1ea3i b\u00f3ng \u0111\u00e1','gi\u1ea3i v\u00f4 \u0111\u1ecbch','gi\u1ea3i \u0111ua','gi\u1ea3i qu\u1ea7n v\u1ee3t','fifa','cup ','cup 2','c\u00fap ','grand prix','\u0111\u1ed9ng \u0111\u1ea5t','tr\u1eadn ','b\u00e3o ','tr\u01b0ng c\u1ea7u','th\u1ebf v\u1eadn h\u1ed9i','classic 2025','prima categoria','afc ']):return 'event_candidate','title: event indicator'
 return 'uncertain','not enough reliable evidence from title'
rows=[]
for i,x in enumerate(logs):
 page=p1.get(x['pageid'],{}); group,reason=category(x['title'])
 prior=old_review[i]
 if i<21:
  prev=prior['classification']
  mapping={'s\u1ef1 ki\u1ec7n':'event_candidate','c\u00f4ng tr\u00ecnh':'construction_candidate','kh\u00f4ng ph\u00f9 h\u1ee3p':'clearly_unrelated','chuy\u1ec3n h\u01b0\u1edbng hi\u1ec7n t\u1ea1i':'clearly_unrelated','\u0111\u1ecbnh h\u01b0\u1edbng':'clearly_unrelated'}
  group=mapping.get(prev,group);reason='content reviewed 09A: '+prev
 row={'logid':x['logid'],'pageid':x['pageid'],'title_at_log':x['title'],'current_title':page.get('title'),'timestamp_utc':x['timestamp_utc'],'preliminary_group':group,'screen_reason':reason,'evidence_level':'content_reviewed_09A' if i<21 else 'title_screened','title_screened':True,'content_reviewed':i<21,'current_redirect':'redirect' in page,'has_current_extract':bool(page.get('extract')),'current_qid_candidate':page.get('pageprops',{}).get('wikibase_item')}
 rows.append(row)
groups=['event_candidate','construction_candidate','organization_candidate','award_candidate']
first={}
for x in rows:
 if x['pageid'] not in first: first[x['pageid']]=x
pools={g:[] for g in groups}
for x in first.values():
 if x['preliminary_group'] in pools and x['pageid'] not in old_ids and not x['current_redirect']:
  pools[x['preliminary_group']].append(x)
for g in groups:pools[g].sort(key=lambda x:(0 if '2025' in x['title_at_log'] else 1,x['timestamp_utc'],x['logid']))
selected=[]
while len(selected)<15 and any(pools[g] for g in groups):
 for g in groups:
  if pools[g] and len(selected)<15:
   x=pools[g].pop(0)
   selected.append({'selection_index':len(selected)+1,**x,'selection_rule':'round robin by group; within group 2025 title first, then timestamp and logid; first log per pageid; exclude 09A researched and current redirects','research_status':'not_started'})
def write(name,arr):
 with (out/name).open('x',encoding='utf8',newline='\n') as f:
  for x in arr:f.write(json.dumps(x,ensure_ascii=False)+'\n')
write('screening.jsonl',rows);write('selected_locked.jsonl',selected)
inputs=[old/'scope_locked.json',old/'api_fetch/logs.jsonl',old/'page_fetch/pages.jsonl',old/'page_fetch_full/pages.jsonl',old/'review_partial/classification.jsonl']
manifest={'source_hashes':{str(x):hashlib.sha256(x.read_bytes()).hexdigest() for x in inputs},'selection_rule':'Fixed before independent research: round robin event, construction, organization, award; 2025 in title first within group, then timestamp and log ID; first log per page ID; exclude 5 prior researched and current redirects; stop at 15. Title is a screening clue, not proof.','old_09a_scope_policy_note':'User 09B explicitly requests 2025 priority and group diversification; this replaces 09A selection-order proposal for 15 new candidates only.','selected_count':len(selected)}
(out/'selection_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'groups':dict(collections.Counter(x['preliminary_group'] for x in rows)),'selected':[{k:x[k] for k in ['selection_index','title_at_log','preliminary_group','timestamp_utc','has_current_extract']} for x in selected]},ensure_ascii=False))

