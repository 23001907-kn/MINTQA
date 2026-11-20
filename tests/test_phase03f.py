import csv,json
from pathlib import Path
from src.io_utils import read_jsonl
from src.review_cli import read_decisions,validate_batch
from src.gold_policy import eligibility
from src.review_import import source_claim_evidence_catalog
import pytest


def test_empty_pending_and_partial(tmp_path):
    p=tmp_path/'review.csv'
    p.write_text('review_id,target_id,reviewer_id,decision,reviewed_at,evidence_reference_ids,rationale,review_version\n,f,,,,,,\n',encoding='utf8')
    assert read_decisions(p,'fact')==[]
    p.write_text('review_id,target_id,reviewer_id,decision,reviewed_at,evidence_reference_ids,rationale,review_version\nr,f,,APPROVED,,,,1\n',encoding='utf8')
    with pytest.raises(ValueError):validate_batch(read_decisions(p,'fact'),{'f':{}},{},{},[])


def test_gold_gate_release_disabled():
    full=dict(facts_approved=True,evidence_complete=True,chain_approved=True,historical_accepted=True,answer_identity_resolved=True,conflict_resolved=True,semantic_unambiguous=True)
    assert eligibility(**full)['GOLD_ELIGIBLE'] and not eligibility(**full)['RELEASED']
    assert not eligibility(**{**full,'answer_identity_resolved':False})['GOLD_ELIGIBLE']
    assert eligibility(**full,release_permitted=True)['RELEASED']


def test_synthetic_import_snapshots_and_supersession(tmp_path):
    from src.review_import import source_claim_evidence_catalog,append_new_history
    url='https://bvhttdl.gov.vn/thong-cao-bao-chi-ky-niem-250-nam-ngay-sinh-dai-thi-hao-nguyen-du-danh-nhan-van-hoa-the-gioi-17652015-7219.htm'
    claims=[{'source_claim_id':k,'source_url':url,'revision_id':None,'source_content_hash':'a'*64,'original_source_text':'fixture'} for k in ('f1','f2')]
    facts={c['source_claim_id']:c for c in claims};chains={'c':{'fact_ids':['f1','f2']}};evidence=source_claim_evidence_catalog(claims)
    base={'target_type':'fact','reviewer_id':'synthetic','decision':'APPROVED','reviewed_at':'2024-01-01T00:00:00+00:00','rationale':'fixture','review_version':'1'}
    f1={**base,'review_id':'r1','fact_id':'f1','source_reference_ids':['evidence:f1']};f2={**base,'review_id':'r2','fact_id':'f2','source_reference_ids':['evidence:f2']}
    c={**base,'review_id':'r3','target_type':'chain','chain_id':'c','semantic_approval':True,'source_reference_ids':['evidence:f1']}
    with pytest.raises(ValueError):validate_batch([f1,c],facts,chains,evidence,[])
    assert len(validate_batch([f1,f2,c],facts,chains,evidence,[]))==3
    out=tmp_path/'history.jsonl';append_new_history(out,[f1,f2,c],facts,chains,evidence)
    with pytest.raises(FileExistsError):append_new_history(out,[f1],facts,chains,evidence)
    change={**f1,'review_id':'r4','review_version':'2','decision':'REJECTED'}
    with pytest.raises(ValueError):validate_batch([change],facts,chains,evidence,[f1])
    assert validate_batch([{**change,'supersedes_review_id':'r1'}],facts,chains,evidence,[f1])
