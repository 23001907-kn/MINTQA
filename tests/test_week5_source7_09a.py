import datetime, importlib.util, json, pathlib
import pytest
ROOT=pathlib.Path(__file__).resolve().parents[1]
R=ROOT/'data/week5/runs/prompt09a_20261209'
def load():
 spec=importlib.util.spec_from_file_location('source7_09a',ROOT/'scripts/week5_source7_09a.py')
 mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
def jsonl(p):
 return [json.loads(s) for s in p.read_text(encoding='utf8').splitlines()]
def test_vietnam_quarter_boundaries_and_namespace():
 scope=json.loads((R/'scope_locked.json').read_text(encoding='utf8'))
 assert scope['quarters'][0]['start']=='2024-12-31T17:00:00Z'
 assert scope['quarters'][-1]['end']=='2025-12-31T16:59:59Z'
 assert scope['query']['lenamespace']==0 and scope['query']['ledir']=='newer'
 for a,b in zip(scope['quarters'],scope['quarters'][1:]):
  da=datetime.datetime.fromisoformat(a['end'].replace('Z','+00:00'))
  db=datetime.datetime.fromisoformat(b['start'].replace('Z','+00:00'))
  assert (db-da).total_seconds()==1
def test_continue_and_log_bounds():
 scope=json.loads((R/'scope_locked.json').read_text(encoding='utf8'))
 token={'continue':'-||','lecontinue':'20250103164139|38223134'}
 assert all(load().select_params(scope,scope['quarters'][0],token)[k]==v for k,v in token.items())
 logs=jsonl(R/'api_fetch/logs.jsonl'); requests=jsonl(R/'api_fetch/requests.jsonl')
 assert len(logs)==len({x['logid'] for x in logs})==800 and all(x['ns']==0 for x in logs)
 assert len(requests)==8 and all(x['access_status']=='ok' for x in requests)
 assert all(x['params'].get('lecontinue') for x in requests if x['batch_index']==2)
def test_partial_review_no_unsupported_facts():
 rows=jsonl(R/'review_partial/classification.jsonl')
 assert len(rows)==800 and sum(x['classification']=='not_reviewed' for x in rows)==779
 assert (R/'review_partial/facts.jsonl').read_text(encoding='utf8')==''
 assert all(x['review']['independent_url'].startswith('https://') for x in rows if x['review'])
 assert len([x for x in rows if x['review']])==5
def test_utf8_and_statistics():
 rows=jsonl(R/'review_partial/classification.jsonl')
 stat=json.loads((R/'review_partial/statistics.json').read_text(encoding='utf8'))
 assert rows[0]['title']=='T\u00edn ng\u01b0\u1ee1ng d\u00e2n gian Trung Hoa'
 assert stat['log_count']==len(rows) and stat['unresolved_candidate']==1
def test_never_overwrite(tmp_path):
 with pytest.raises(FileExistsError): load().run(tmp_path)

