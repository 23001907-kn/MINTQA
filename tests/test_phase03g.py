import json,os,subprocess,sys
import pytest
from src.export_gold_preview import derive
from src.review_cli import validate_batch
from src.review_import import source_claim_evidence_catalog


@pytest.fixture
def synthetic():
    ministry='https://bvhttdl.gov.vn/thong-cao-bao-chi-ky-niem-250-nam-ngay-sinh-dai-thi-hao-nguyen-du-danh-nhan-van-hoa-the-gioi-17652015-7219.htm'
    facts=[{'source_claim_id':'f1','source_url':'https://vi.wikipedia.org/wiki/A?oldid=1','revision_id':1,'source_content_hash':'b'*64,'original_source_text':'fixture','subject_id':'Q1','relation_id':'P50','object_id':'Q2','object_text':'author'},
           {'source_claim_id':'f2','source_url':ministry,'revision_id':None,'source_content_hash':'a'*64,'original_source_text':'fixture','subject_id':'Q2','relation_id':'P19','object_id':None,'object_text':'Th\u0103ng Long'}]
    chains=[{'chain_id':'c1','fact_ids':['f1','f2'],'entity_path':['Q1','Q2',None],'relation_path':['P50','P19'],'answer_text':'Th\u0103ng Long'}]
    base={'reviewer_id':'real-reviewer','decision':'APPROVED','reviewed_at':'2024-01-01T00:00:00+07:00','rationale':'fixture','review_version':'1'}
    a={**base,'review_id':'r1','target_type':'fact','fact_id':'f1','source_reference_ids':['evidence:f1']}
    b={**base,'review_id':'r2','target_type':'fact','fact_id':'f2','source_reference_ids':['evidence:f2']}
    c={**base,'review_id':'r3','target_type':'chain','chain_id':'c1','source_reference_ids':['evidence:f1','evidence:f2'],
       'semantic_approval':True,'historical_accepted':True,'answer_identity_accepted':True,'conflict_resolved':True,'temporal_accepted':True,'answer_unambiguous':True}
    return facts,chains,[a,b,c]


def test_real_policy_synthetic_positive_and_negative(synthetic):
    facts,chains,h=synthetic;allowed={'real-reviewer'};proof={'f1':True,'f2':True}
    out=derive(facts,chains,h,allowed,proof)
    assert len(out)==1 and out[0]['gold_eligible'] and out[0]['released'] is False
    assert out[0]['answer']['kind']=='source_native_location' and out[0]['answer']['label_vi']=='Th\u0103ng Long'
    assert out==derive(facts,chains,h,allowed,proof)
    assert derive(facts,chains,[],allowed,proof)==[]
    assert derive(facts,chains,h[:-1],allowed,proof)==[]
    assert derive(facts,chains,[*h[:2],{**h[2],'conflict_resolved':False}],allowed,proof)==[]
    assert derive(facts,chains,h,allowed,{'f1':True,'f2':False})==[]
    assert derive(facts,[{**chains[0],'answer_text':'Wrong'}],h,allowed,proof)==[]
    with pytest.raises(ValueError):derive(facts,chains,h,set(),proof)
    with pytest.raises(ValueError):derive(facts,chains,[h[0],h[2]],allowed,proof)
    with pytest.raises(ValueError):derive(facts,chains,[*h[:2],{**h[2],'source_reference_ids':['wrong']}],allowed,proof)
    with pytest.raises(ValueError):derive(facts,chains,[{**h[0],'reviewer_id':''},*h[1:]],allowed,proof)
    with pytest.raises(ValueError):derive(facts,chains,[{**h[0],'reviewed_at':'2024-01-01T00:00:00'},*h[1:]],allowed,proof)
    with pytest.raises(ValueError):derive(facts,chains,[h[0],h[0]],allowed,proof)


def test_rejection_and_superseding_revokes(synthetic):
    facts,chains,h=synthetic;allowed={'real-reviewer'};proof={'f1':True,'f2':True}
    change={**h[0],'review_id':'r4','decision':'REJECTED','review_version':'2','supersedes_review_id':'r1'}
    assert derive(facts,chains,h+[change],allowed,proof)==[]
    with pytest.raises(ValueError):derive(facts,chains,h+[{**change,'supersedes_review_id':''}],allowed,proof)


def test_windows_ascii_cli():
    env={**os.environ,'PYTHONIOENCODING':'cp1252'}
    result=subprocess.run([sys.executable,'-m','src.export_gold_preview','--output','data/candidates/thu-nghiem.jsonl','--dry-run'],capture_output=True,env=env)
    assert result.returncode==0 and json.loads(result.stdout)['gold_eligible']==0


def test_wrong_fact_reference_and_ambiguous_identity(synthetic):
    facts,chains,h=synthetic;allowed={'real-reviewer'};proof={'f1':True,'f2':True}
    with pytest.raises(ValueError): derive(facts,chains,[{**h[0],'fact_id':'bad'},*h[1:]],allowed,proof)
    assert derive(facts,chains,[*h[:2],{**h[2],'answer_identity_accepted':False}],allowed,proof)==[]
    assert derive(facts,chains,[*h[:2],{**h[2],'source_reference_ids':['evidence:f1']}],allowed,proof)==[]


def test_archived_inputs_match():
    from src.review_cli import load_jsonl
    from src.export_gold_preview import archive_checks
    claims=load_jsonl('data/candidates/source_first_facts.jsonl')
    assert all(archive_checks(claims).values())


def test_fact_reapproval_requires_new_chain_review(synthetic):
    facts,chains,h=synthetic; proof={'f1':True,'f2':True}; allowed={'real-reviewer'}
    changed={**h[0],'review_id':'r4','review_version':'2'}
    assert derive(facts,chains,h+[changed],allowed,proof)==[]
