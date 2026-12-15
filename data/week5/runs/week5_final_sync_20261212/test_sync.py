import pathlib,json,collections,hashlib,importlib.util
P=pathlib.Path(__file__).resolve().parent;ROOT=pathlib.Path('data/week5')
def rows(n):
 with (P/n).open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def test_locked_samples():
 old=ROOT/'runs/evidence_resolution_20261212/sample_reviews_updated.jsonl'
 with old.open(encoding='utf8') as f:prev=[json.loads(x) for x in f if x.strip()]
 now=rows('sample_reviews_updated.jsonl')
 assert [(r['fact_id'],r['source_id']) for r in prev]==[(r['fact_id'],r['source_id']) for r in now] and len(now)==77
 assert collections.Counter(r['verdict'] for r in now)=={'PASS':3,'UNVERIFIED':74}
def test_candidate_attributions_and_pass_evidence():
 data=rows('candidate_facts.jsonl');ids=[x['fact_id'] for x in data];assert len(ids)==len(set(ids))==11720
 lookup={x['fact_id']:x for x in data}
 for id,sid in [('S2-03A-UPD-QUANGNINH-CHUTICH','5'),('S7-09B-F1-JPN2025-VENUE','7')]:
  x=lookup[id];assert x['check_result']=='PASS' and x['checks_by_source'][sid]['verdict']=='PASS'
  assert all(x['checks_by_source'][sid]['conditions'][k] in ('PASS','N/A') for k in ('C1','C2','C3','C4','C5'))
  assert x['checks_by_source'][sid]['condition_evidence']
 assert set(lookup['S2-03A-UPD-QUANGNINH-CHUTICH']['source_ids'])=={'2','5'}
def test_20_columns():
 a=rows('candidate_facts_20_fields.jsonl');assert len(a)==11720 and all(len(x)==20 for x in a)
def test_all_reviewed_identities_have_evidence_and_stay_unverified():
 changes=rows('new_condition_changes.jsonl');assert len(changes)==29 and len({x['fact_id'] for x in changes})==29
 sample={x['fact_id']:x for x in rows('sample_reviews_updated.jsonl') if x['source_id']=='2'}
 for x in changes:
  assert x['evidence']['article']==1 and x['evidence']['source_pdf'] and x['evidence']['page'] in (1,2,3,4)
  r=sample[x['fact_id']];assert r['conditions']['C4']['status']=='PASS' and r['conditions']['C2']['status']=='UNKNOWN' and r['verdict']=='UNVERIFIED'
def test_temp_identifiers_distinct():
 regs=json.loads((P/'temporary_entity_registry.json').read_text(encoding='utf8'));assert len(regs)==len({x['id'] for x in regs})
 assert all(x['is_wikidata_qid'] is False for x in regs)
def test_missing_samples_no_wilson():
 a=json.loads((P/'source_sample_statistics.json').read_text(encoding='utf8'))
 assert all(x['wilson95'] is None and x['projected_yield'] is None for x in a if x['UNVERIFIED'])
 assert next(x for x in a if x['source_id']=='6')['PASS']==1
def test_popularity_unchanged():
 p=P/'popularity_results.jsonl';old=ROOT/'runs/week5_completion_20261212/popularity_results.jsonl'
 assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256(old.read_bytes()).digest()
def test_pdf_data_match():
 a=json.loads((P/'pdf_comparison.json').read_text(encoding='utf8'));assert a['match'] and a['page_count']==4 and a['lines_checked']==102
def test_f1_date_kept_unknown():
 a=json.loads((P/'f1_date_review.json').read_text(encoding='utf8'));assert a['C2']=='UNKNOWN' and a['revision_id']==2281058729 and not a['new_revision_checked']
def test_stat_cross_checks():
 s=json.loads((P/'summary.json').read_text(encoding='utf8'));assert s['sample_verdicts']=={'PASS':3,'UNVERIFIED':74}
 assert s['condition_unknown']=={'C1':10,'C2':70,'C3':4,'C4':42,'C5':47} and s['verified_updated_ids']==1
