"""Machine-check what can be checked without treating candidates as accepted facts."""
import csv,json,collections
from pathlib import Path
p=Path('data/week5/work')
with (p/'source1_clauses.csv').open(encoding='utf-8-sig',newline='') as f: clauses=list(csv.DictReader(f))
with (p/'source1_parent_candidates.csv').open(encoding='utf-8-sig',newline='') as f: candidates=list(csv.DictReader(f))
with (p/'source2_mergers.csv').open(encoding='utf-8-sig',newline='') as f: mergers=list(csv.DictReader(f))
audit=json.loads((p/'source1_audit.json').read_text(encoding='utf8'))
report={'source1':{'resolutions_with_sequential_clauses':sum(x['numbering_ok'] for x in audit),'resolutions_expected':34,'clauses':len(clauses),'subject_unparsed':sum(not x['subject_candidate'] for x in clauses),'candidate_parent_facts':len(candidates),'candidates_with_both_qids':sum(bool(x['subject_qid'] and x['object_qid']) for x in candidates),'verified_pass':sum(x['check_result']=='pass' for x in candidates),'coverage_note':'Sequential numbering does not guarantee correct extraction, legal identity, or semantic completeness.'},'source2':{'merger_events':len(mergers),'old_unit_relations_candidate':sum(int(x['old_count']) for x in mergers),'verified_pass':0},'requirements':{'source1_to_5_complete':False,'source6_to_7_scan_complete':False,'sample_verification_wilson_complete':False,'popularity_complete':False,'minimums_assessed':'unknown: no verified fact counts or completed question sets'}}
(p/'status.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(report,ensure_ascii=False,indent=2))
