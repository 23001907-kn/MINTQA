import json,hashlib,pathlib,collections
p=pathlib.Path('data/week5/runs/prompt07f_20261209'); r=lambda x:[json.loads(s) for s in x.read_text(encoding='utf8').splitlines()]
v=r(p/'source1_verdicts_final.jsonl'); s=r(pathlib.Path('data/week5/runs/prompt07b_20261209/sample_1_v2.jsonl'))
m=json.loads((p/'manifest_07f.json').read_text(encoding='utf8')); st=json.loads((p/'source1_statistics_final.json').read_text(encoding='utf8'))
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
assert len(v)==30 and [x['fact_id'] for x in v]==[x['fact_id'] for x in s]
assert sha(pathlib.Path('data/week5/runs/prompt07b_20261209/sample_1_v2.jsonl'))==m['sample_sha256']
assert all(sha(pathlib.Path(k))==h for k,h in m['input_sha256'].items())
for x in v:
 c=x['conditions']; assert set(c)=={'C1','C2','C3','C4','C5'} and x['work_status']=='checked'
 assert c['C1']=='PASS' and c['C2']=='UNVERIFIED' and c['C3']=='N/A' and c['C4']=='UNVERIFIED'
 assert x['condition_evidence']['C1']['page'] and pathlib.Path(x['condition_evidence']['C1']['pdf_path']).exists()
 assert x['verdict']==('FAIL' if 'FAIL' in c.values() else 'UNVERIFIED' if 'UNVERIFIED' in c.values() else 'PASS')
 if c['C5']=='PASS': assert x['object'].casefold() not in x['condition_evidence']['C5']['question'].casefold()
 assert json.loads(json.dumps(x,ensure_ascii=False))==x
for k in ['C1','C2','C3','C4','C5']: assert st['condition_counts'][k]==dict(collections.Counter(x['conditions'][k] for x in v))
assert st['n_decided']==0 and st['wilson_95'] is None and st['projected_yield'] is None
a=pathlib.Path('data/week5/runs/prompt07e_20261209'); b=p/'replay_07e'
assert all(sha(a/x)==sha(b/x) for x in ['verdicts.jsonl','statistics.json','manifest.json','wikidata_attempts.json'])
assert any('t\u1ec9nh' in x['subject'] for x in r(b/'verdicts.jsonl'))
print('07F integrity, sample, source trace, independent verdict, no leakage, UTF-8 and replay: PASS')

