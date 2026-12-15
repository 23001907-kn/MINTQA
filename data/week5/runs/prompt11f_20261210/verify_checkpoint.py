import json, pathlib, shutil, datetime
import scripts.week5_popularity_11e as e
p=pathlib.Path('data/week5/runs/prompt11f_20261210')
a=json.loads((p/'baseline_checkpoint.json').read_text(encoding='utf8'))
b=json.loads((p/'checkpoint.json').read_text(encoding='utf8'))
old=pathlib.Path('data/week5/runs/prompt11e_20261210/pilot_v2/checkpoint.json')
assert e.sha(old)==e.sha(p/'baseline_checkpoint.json')=='72135e24c2e0cbefb7f1bd34c678a4dfe654b17d9ded11c14dcfb41401c01089'
assert e.hashes()==a['hashes']==b['hashes']
assert b['pages_total']>=a['pages_total'] and b['pages_eligible']>=a['pages_eligible'] and b['sentences']>=a['sentences']
assert b['parser_errors']==a['parser_errors']==[] and b['reference_disagreements']==0
for name in a['policies']:
 assert all(x<=y for x,y in zip(a['counts'][name],b['counts'][name]))
 assert all(b['evidence'][name].get(k)==v for k,v in a['evidence'][name].items())
 assert len(b['evidence'][name])==len(set(b['evidence'][name]))
previous=p/('checkpoint_50000.json' if b['pages_eligible']>50000 else 'checkpoint_30000.json')
if previous.exists() and b['pages_eligible']>int(previous.stem.split('_')[-1]):
 c=json.loads(previous.read_text(encoding='utf8'))
 assert c['hashes']==b['hashes'] and c['pages_total']<b['pages_total'] and c['sentences']<b['sentences']
 for name in c['policies']:
  assert all(x<=y for x,y in zip(c['counts'][name],b['counts'][name]))
  assert all(b['evidence'][name].get(k)==v for k,v in c['evidence'][name].items())
results=json.loads((p/'fact_results.json').read_text(encoding='utf8'))
assert len(results)==1000
assert b['eof'] or all(v['fact_pop_2026'] is None and v['status']!='zero_verified' for r in results for v in r['results'].values())
files=sorted(pathlib.Path('data/week5/runs/prompt11b_20261209').glob('request_*.json'))
times=[json.loads(f.read_text(encoding='utf8')).get('time_utc') for f in files]
report={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_checkpoint_sha256':e.sha(old),'checkpoint_sha256':e.sha(p/'checkpoint.json'),'hashes':b['hashes'],'alias_metadata_request_times_utc':times,'alias_metadata_limit':'Object requests as logged; older subject cache has no exact retrieval timestamp. Aliases are not proven as of dump 2026-11-01.','metric_name':'fact_pop_dump2026_alias_current','policies':b['policies'],'pages_total':b['pages_total'],'pages_eligible':b['pages_eligible'],'sentences':b['sentences'],'eof':b['eof'],'parser_errors':b['parser_errors'],'reference_disagreements':b['reference_disagreements'],'wall_seconds_cumulative':b['wall_seconds'],'wall_seconds_this_chunk':b['wall_seconds']-a['wall_seconds'],'eligible_pages_this_chunk':b['pages_eligible']-a['pages_eligible'],'peak_rss_bytes':b['peak_rss_bytes'],'partial_match_facts':{k:sum(x>0 for x in v) for k,v in b['counts'].items()},'preserved_previous_evidence':True,'old_run_checkpoint_unchanged':True,'official_fact_pop_count':0,'zero_verified_count':0,'na_count_per_policy':1000}
(p/'qa_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
shutil.copyfile(p/'checkpoint.json',p/('checkpoint_%d.json'%b['pages_eligible']))
print(json.dumps(report,ensure_ascii=False,indent=2))