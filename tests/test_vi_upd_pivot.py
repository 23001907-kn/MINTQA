from src.vi_upd_pivot import evaluate,validate_question,dedup_by_id,date_status,domain_statistics
def complete(label='Updated'):
 c={k:{'status':'PASS','evidence':'evidence://reviewed'} for k in ('C1','C2','C3','C4','C5')}
 return {'fact_id':'fixture','label':label,'conditions':c,'old_value_T1':'old','new_value_T2':'new','effective_date':'2025-06-10','same_subject_relation_verified':True,'single_value_verified':True,'evidence_T1':'old-source','evidence_T2':'new-source','identity_verified':True,'answer_unique_verified':True}
def test_updated_pass_requires_all_support():
 r=complete();assert evaluate(r)['verdict']=='PASS';r['evidence_T1']=None;assert evaluate(r)['verdict']=='UNVERIFIED'
def test_unverified_does_not_become_fail():
 r=complete();r['conditions']['C1']={'status':'UNVERIFIED'};assert evaluate(r)['verdict']=='UNVERIFIED'
def test_fail_requires_specific_evidence():
 r=complete();r['conditions']['C1']={'status':'FAIL'};assert evaluate(r)['verdict']=='UNVERIFIED';r['conditions']['C1']['evidence']='source';assert evaluate(r)['verdict']=='FAIL'
def test_new_kg_new_require_absence_and_correct_time():
 r=complete('New');assert evaluate(r)['verdict']=='UNVERIFIED';r.update(t1_statement_status='absent',t1_revision_id=123,property_mapping_verified=True);assert evaluate(r)['verdict']=='PASS'
 r['label']='KG-new';r['effective_date']='2024-08-01';assert evaluate(r)['verdict']=='PASS';r['effective_date']='2025-01-01';assert evaluate(r)['verdict']=='UNVERIFIED'
def test_bad_date_and_same_old_new_cannot_pass():
 r=complete();r['effective_date']='2026-01-01';assert evaluate(r)['verdict']=='UNVERIFIED';r=complete();r['new_value_T2']='old';assert evaluate(r)['verdict']=='UNVERIFIED';assert date_status('2025-02-30')=='UNVERIFIED'
def test_question_exactly_one_u_and_unique_answer():
 f={'fact_id':'f','label':'Updated','verdict':'PASS','new_value_T2':'new'};q={'fact_id':'f','hop_labels':['O','U'],'answer':'new','answer_unique_verified':True,'answer_uniqueness_evidence':'review'}
 assert validate_question(q,f)['valid'];q['hop_labels']=['U','U'];assert not validate_question(q,f)['valid'];q['hop_labels']=['U'];q['answer']='old';assert not validate_question(q,f)['valid']
def test_dedup_only_same_id_and_agreeing_content():
 a={'fact_id':'a','subject':'s','relation':'r','old_value_T1':'x','new_value_T2':'y','source_ids':['2']};b={**a,'source_ids':['5']}
 x=dedup_by_id([a,b]);assert len(x)==1 and x[0]['source_ids']==['2','5']
 b['new_value_T2']='z'
 try:dedup_by_id([a,b]);assert False
 except ValueError:pass
def test_domain_denominator_empty_and_multiple_domains():
 assert domain_statistics([])['personnel_share'] is None
 z=domain_statistics([{'status':'VERIFIED','domains':['nhân sự','hành chính']},{'status':'DRAFT_UNVERIFIED','domains':['nhân sự']}]);assert z['denominator']==1 and z['personnel_share']==1 and z['administrative_share']==1
def test_identity_not_qid_syntax_alone():
 r=complete();r['identity_verified']=False;assert evaluate(r)['verdict']=='UNVERIFIED'
from src.label_definition_metrics import question_accuracy,updated_old_answer_rate,reliability,pairwise_spearman,sensitivity
def test_section9_grouped_accuracy_and_old_response():
 rows=[{'hop_count':1,'model':'m','temporal_label':'New','correct':False,'benchmark':'VI-UPD','mode':'closed_book','answered_old_value':True,'cutoff_relation':'before_effective'},{'hop_count':1,'model':'m','temporal_label':'Old','correct':True}]
 z=question_accuracy(rows);assert len(z)==2 and {v['label']:v['accuracy'] for v in z}=={'New':0,'Old':1}
 assert updated_old_answer_rate(rows)[0]['old_answer_rate']==1
def test_section9_pairwise_missing_and_independent_humans():
 assert reliability([])['kappa'] is None
 r=[{'question_id':'q1','reviewer_id':'a','is_error':True},{'question_id':'q1','reviewer_id':'a','is_error':False}]
 assert reliability(r)['n_pairs']==0
 r=[{'question_id':'q1','reviewer_id':'a','is_error':True},{'question_id':'q1','reviewer_id':'b','is_error':True},{'question_id':'q2','reviewer_id':'a','is_error':False},{'question_id':'q2','reviewer_id':'b','is_error':False}]
 assert reliability(r)['kappa']==1 and reliability(r)['section_6_6_gate']=='NOT_MEASURABLE'
 assert pairwise_spearman([{'x':0,'y':None}],['x','y'])['x']['y']=={'n':0,'rho':None}
def test_section9_extremes_are_explicit():
 row={'model':'m','temporal_label':'Old','correct':True,'all_facts_extreme':{'fact_pop':{'20':'top'}}}
 z=sensitivity([row]);assert len(z)==1 and z[0]['threshold_percent']==20 and z[0]['n']==1