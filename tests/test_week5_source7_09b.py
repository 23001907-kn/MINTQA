import json, pathlib, hashlib, collections
from src.week5_pipeline import REQUIRED, Fact
P=pathlib.Path('data/week5/runs/prompt09b_20261209')
def load(n):return [json.loads(x) for x in (P/n).read_text(encoding='utf8').splitlines()]
def test_ids_and_groups():
 r=load('screening.jsonl'); old=[json.loads(x) for x in pathlib.Path('data/week5/runs/prompt09a_20261209/api_fetch/logs.jsonl').read_text(encoding='utf8').splitlines()]
 assert len(r)==len(old)==800 and {x['logid'] for x in r}=={x['logid'] for x in old}
 assert len({x['logid'] for x in r})==800 and len({x['pageid'] for x in r if x['pageid']>0})==636
 assert sum(x['pageid']==0 for x in r)==158 and sum(collections.Counter(x['preliminary_group'] for x in r).values())==800
def test_content_not_title():
 r=load('screening_enriched.jsonl'); assert all(x['title_screened'] for x in r); assert sum(x['content_reviewed'] for x in r)==35
 assert any(x['title_screened'] and not x['content_reviewed'] for x in r)
def test_research_budget_and_identity():
 s=load('selected_locked.jsonl'); assert len(s)==15 and len({x['pageid'] for x in s})==15 and all(x['pageid']>0 for x in s)
 assert len(load('research.jsonl'))+5==20
def test_fact_evidence_and_no_premature_pass():
 facts=load('facts.jsonl'); states=load('fact_status.jsonl'); assert len(facts)==2
 for x,y in zip(facts,states):
  assert tuple(x)==REQUIRED and x['label']=='New' and x['check_result']=='not_checked' and not y['wikidata_verified'] and not y['benchmark_verified']
  assert x['doc_url'].startswith('https://www.formula1.com/') and x['effective_date']=='2025-04-06'
 assert facts[0]['object_qid'] is None and facts[1]['object_qid']=='Q174170'
 assert len({(x['subject_qid'],x['relation'],x['object_qid'] or x['object']) for x in facts})==2
def test_replay_and_old_hashes():
 m=json.loads((P/'selection_manifest.json').read_text(encoding='utf8'))
 for path,h in m['source_hashes'].items():assert hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()==h
 for n in ('screening.jsonl','selected_locked.jsonl','selection_manifest.json'):assert (P/n).read_bytes()==(P/'replay'/n).read_bytes()
def test_zero_id_limitation_disclosed():
 s=json.loads((P/'statistics.json').read_text(encoding='utf8')); assert s['missing_pageid_zero_logs']==158 and 'biased' in s['selection_limitation']
 assert json.loads((P/'limitations.json').read_text(encoding='utf8'))['pageid_zero']
