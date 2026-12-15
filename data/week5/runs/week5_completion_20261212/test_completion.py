import json,pathlib,collections
P=pathlib.Path(__file__).resolve().parent
ROOT=pathlib.Path('data/week5')
def readl(p):
 with p.open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def test_date_changes_evidenced():
 changes=readl(P/'date_change_log.jsonl');assert len(changes)==52
 assert len({x['fact_id'] for x in changes})==52
 assert all(x['new']=='2025-06-12' and x['event_date_inferred'] is False for x in changes)
def test_facts_preserve_ids_and_values():
 old=readl(ROOT/'final_three_tasks_20261211/candidate_facts.jsonl');new=readl(P/'candidate_facts.jsonl')
 assert {x['fact_id'] for x in old}=={x['fact_id'] for x in new}
 assert len(new)==len(old)==11720
 for x in new:
  if x['fact_id'].startswith('S2-') and x['label']=='New':
   assert x['effective_date_basis']['government_operation_date']=='2025-07-01'
def test_exact_20_fields():
 data=readl(P/'candidate_facts_20_fields.jsonl'); assert len(data)==11720 and all(len(x)==20 for x in data)
def test_fixed_sample_and_conditions():
 old=readl(ROOT/'runs/label_verification_20261212/sample_verification_final.jsonl');new=readl(P/'sample_verification_final.jsonl')
 assert [(x['source_id'],x['fact_id']) for x in old]==[(x['source_id'],x['fact_id']) for x in new]
 assert collections.Counter(x['verdict'] for x in new)==collections.Counter(x['verdict'] for x in old)
 assert all(x['verdict']=='UNVERIFIED' for x in new if x['fact_id'] in ['S2-03A-UPD-QUANGNINH-CHUTICH','S5-06A-UPD-QUANGNINH-BITHU'])
def test_wilson_and_data_counts():
 summary=json.loads((P/'summary.json').read_text(encoding='utf8'))
 assert summary['date_unique']==57 and summary['date_attribution']==59
 assert summary['total_unique_fact_ids']==11720
 assert all(r['wilson95'] is None for r in summary['rows'] if r['UNVERIFIED'])
def test_report_matches_lines():
 assert json.loads((P/'pdf_comparison.json').read_text(encoding='utf8'))['match']
def test_predecessor_and_date_not_confused():
 events=readl(P/'date_change_log.jsonl')
 assert all(e['old'] is None and e['article1_clause'] in range(1,24) for e in events)
