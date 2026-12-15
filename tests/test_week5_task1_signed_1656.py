import collections
import hashlib
import json
from pathlib import Path

P=Path('data/week5/work/task1_semantic_scan_20261213')
ST=Path('data/week5/work/task1_delivery_1656_20261213')

def read(p):
 return [json.loads(x) for x in p.read_text(encoding='utf8').splitlines()]

def test_signed_evidence_and_scope():
 ev=read(P/'signed_new_evidence.jsonl')
 assert len(ev)==27
 assert collections.Counter(x['clause'] for x in ev)=={14:12,15:5,16:10}
 assert collections.Counter(x['contribution_scope'] for x in ev)=={'whole':3,'partial':22,'remainder':2}
 pdf=Path(ev[0]['signed_pdf'])
 assert hashlib.sha256(pdf.read_bytes()).hexdigest()==ev[0]['signed_pdf_sha256']
 assert all(x['resolution']=='1656/NQ-UBTVQH15' and x['signed_pdf_page']==3 for x in ev)
 rows={x['fact_id']:x for x in read(P/'new_candidate_facts.jsonl')}
 area_only={rows[x['fact_id']]['object'].split(' (')[0] for x in ev if x['scope_basis']=='area_only'}
 assert area_only=={'phường Bồ Đề','phường Ngọc Thụy','phường Yên Sở'}
 assert all(x['fact_effective_date'] is None and x['identity_status']=='pending' for x in ev)

def test_sample_preserved_and_changes_limited():
 old=read(P/'baseline_candidate_facts.jsonl');new=read(ST/'candidate_facts_20_fields.jsonl')
 assert len(old)==12038 and len(new)==12065 and old==new[:len(old)]
 assert len({x['fact_id'] for x in new})==12065
 assert all(len(x)==20 and x['effective_date'] is None and x['check_result']=='UNVERIFIED' for x in new[len(old):])
 assert 'S1-1679-003-parent' not in {x['fact_id'] for x in new}
 changes=read(P/'classifications.jsonl')
 assert len(changes)==1354
 assert collections.Counter(x['classification'] for x in changes)=={'MATCHED_EXISTING':5,'MISSING_FACT':27,'UNRESOLVED':1322}

def test_cross_source_provenance_not_duplicated():
 rows=read(ST/'candidate_facts_20_fields.jsonl')
 both=[r for r in rows if '2' in r['source_id'].split('|') and '5' in r['source_id'].split('|')]
 assert {r['fact_id'] for r in both}=={'S2-03A-UPD-CAOBANG-CHUTICH','S2-03A-UPD-QUANGNINH-CHUTICH'}
