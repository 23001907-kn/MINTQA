from src.source_first import extract_birth,native_id,text_blocks
from src.schemas import QASample, KnowledgeFact


def test_birth_different_from_hometown():
    text='<p>Nguyen Du (1765-1820), sinh t\u1ea1i kinh th\u00e0nh Th\u0103ng Long. Qu\u00ea \u1edf H\u00e0 T\u0129nh.</p>'
    c=extract_birth(text_blocks(text),'Nguyen Du')
    assert len(c)==1 and c[0]['object_text']=='kinh th\u00e0nh Th\u0103ng Long'
    assert c[0]['linking']=='ENTITY_LINKING_PENDING'
    assert extract_birth(['Nguyen Du qu\u00ea \u1edf Ha Tinh.'],'Nguyen Du')==[]
    assert native_id('hash','Q1','P19','x')==native_id('hash','Q1','P19','x')


def test_phase04_input_contract_synthetic_only():
    q=QASample(sample_id='fixture',question_vi='C\u00e2u h\u1ecfi?',answer_vi='A',num_hops=2,chain_id='fixture_chain',subquestions_vi=['Q1','Q2'],subanswers=['B','A'],evidence_urls=['https://example.invalid/x'])
    assert q.num_hops==2 and q.subanswers==['B','A'] and q.chain_id=='fixture_chain'


def test_official_source_hash_provenance():
    from src.review_import import validate_record
    f=KnowledgeFact(fact_id='f',subject_id='Q1',subject_vi='A',relation_id='P19',relation_vi='r',object_vi='B')
    url='https://bvhttdl.gov.vn/thong-cao-bao-chi-ky-niem-250-nam-ngay-sinh-dai-thi-hao-nguyen-du-danh-nhan-van-hoa-the-gioi-17652015-7219.htm'
    record={'review_id':'r','target_type':'fact','fact_id':'f','reviewer_id':'person','decision':'APPROVED','reviewed_at':'2024-01-01T00:00:00+00:00','source_reference_ids':['e'],'rationale':'checked','review_version':'1'}
    evidence={'e':{'fact_id':'f','source_url':url,'source_content_hash':'a'*64,'evidence_passage':'text'}}
    assert validate_record(record,{'f':f},{},evidence,[])
    import pytest
    with pytest.raises(ValueError): validate_record(record,{'f':f},{},{'e':{**evidence['e'],'source_content_hash':'bad'}},[])



def test_source_native_review_catalog_and_chain_prerequisite():
    from src.review_import import source_claim_evidence_catalog,validate_record
    import pytest
    url='https://bvhttdl.gov.vn/thong-cao-bao-chi-ky-niem-250-nam-ngay-sinh-dai-thi-hao-nguyen-du-danh-nhan-van-hoa-the-gioi-17652015-7219.htm'
    claims=[{'source_claim_id':'f','source_url':url,'revision_id':None,'source_content_hash':'a'*64,'original_source_text':'sample'}]
    evidence=source_claim_evidence_catalog(claims);facts={'f':claims[0]};chains={'c':{'fact_ids':['f']}}
    row={'review_id':'r1','target_type':'fact','fact_id':'f','reviewer_id':'test','decision':'APPROVED','reviewed_at':'2024-01-01T00:00:00Z','source_reference_ids':['evidence:f'],'rationale':'test','review_version':'1'}
    assert validate_record(row,facts,chains,evidence,[])
    chain={**row,'review_id':'r2','target_type':'chain','chain_id':'c','semantic_approval':True}
    with pytest.raises(ValueError):validate_record(chain,facts,chains,evidence,[])
    assert validate_record(chain,facts,chains,evidence,[row])
