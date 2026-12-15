import json,hashlib,pathlib,collections
p=pathlib.Path('data/week5/runs/prompt07e_20261209')
r=lambda f:[json.loads(x) for x in open(f,encoding='utf-8') if x.strip()]
s=r('data/week5/runs/prompt07b_20261209/sample_2.jsonl')
v=r(p/'verdicts.jsonl')
m=json.loads((p/'manifest.json').read_text(encoding='utf-8'))
st=json.loads((p/'statistics.json').read_text(encoding='utf-8'))
assert len(v)==30 and [x['fact_id'] for x in v]==[x['fact_id'] for x in s] and len(set(x['fact_id'] for x in v))==30
assert all(x['work_status']=='checked' and set(x['conditions'])=={'C1','C2','C3','C4','C5'} for x in v)
for x in v:
 c=x['conditions']; expected='FAIL' if 'FAIL' in c.values() else 'UNVERIFIED' if 'UNVERIFIED' in c.values() else 'PASS'
 assert x['verdict']==expected
 if x['label']=='New': assert c['C2']!='PASS' and c['C3']=='N/A'
 if x['fact_id'] in [y['fact_id'] for y in s[10:]]:
  assert c['C1']=='PASS' and x['condition_evidence']['C1']['quote'] and x['condition_evidence']['C5']['question']
  if c['C5']=='PASS':
   assert x['object'].split(' (')[0].casefold() not in x['condition_evidence']['C5']['question'].casefold()
ca=next(x for x in v if 'CAOBANG' in x['fact_id'])
assert ca['condition_evidence']['C1']['attempted_pdf_urls'] and ca['condition_evidence']['C3']['t2_source']
assert st['n_decided']==0 and st['wilson_95'] is None and st['pass_rate'] is None
assert all(hashlib.sha256(pathlib.Path(k).read_bytes()).hexdigest()==val for k,val in m['input_sha256'].items())
for key in ['C1','C2','C3','C4','C5']: assert st['conditions'][key]==dict(collections.Counter(x['conditions'][key] for x in v))
print('07E integrity checks: PASS')

