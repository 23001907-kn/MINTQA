import json,hashlib,shutil
from pathlib import Path
P=Path('data/week5'); source=P/'delivery_current'; stage=P/'work/task3_delivery_stage_20261213'; stage.mkdir(parents=True,exist_ok=True)
review=json.loads((P/'work/task3_t1_bot_individual_20261213/verified_review.json').read_text(encoding='utf8'))
found={x['subject']['qid']:x for x in review if x['result']=='FALSE_LONG_TEXT'}
rows=[json.loads(x) for x in (source/'popularity_results.jsonl').read_text(encoding='utf8').splitlines()]
true_evidence=json.loads((P/'work/task3_t1_bot_individual_20261213/verified_true.json').read_text(encoding='utf8'))
changed=[]
for r in rows:
 if r['subject_qid']==true_evidence['qid']:
  assert r['bot_stub']=='unknown'
  r['bot_stub']='true'
  r['bot_stub_missing_reason']=None
  r['bot_stub_evidence']=true_evidence
  if isinstance(r.get('missing_reasons'),dict):r['missing_reasons'].pop('bot_stub',None)
  changed.append(r['fact_id'])
 q=r['subject_qid']
 if q in found:
  assert r['bot_stub']=='unknown'
  x=found[q]
  r['bot_stub']='false'
  r['bot_stub_missing_reason']=None
  r['bot_stub_evidence']={'reason':'Conservative extracted visible prose exceeds 3000 characters at the latest revision before T1; therefore length is not under 1500. Bot creator status not inferred.','conservative_cleaned_length':x['conservative_characters'],'revision_id':x['revision_id'],'timestamp':x['timestamp'],'pageid':x['pageid'],'url':x['url'],'wikidata_T1_revision':x['subject']['wd_t1_revision'],'raw_response':x['batch'],'method':'mwparserfromhell: remove templates, all tags including references, external links, headings, comments and category/file links; strip remaining wikilink markup'}
  if isinstance(r.get('missing_reasons'),dict):r['missing_reasons'].pop('bot_stub',None)
  changed.append(r['fact_id'])
assert len(found)>0 and len(rows)==1000
(stage/'popularity_results.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf8')
for name in ['candidate_facts_20_fields.jsonl','summary.py']:shutil.copy2(source/name,stage/name)
(stage/'bot_changes.json').write_text(json.dumps({'subjects':list(found),'fact_ids':changed,'count_facts':len(changed)},ensure_ascii=False,indent=2),encoding='utf8')
print('subjects',len(found),'facts updated',len(changed))
