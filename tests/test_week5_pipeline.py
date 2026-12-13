import csv
import hashlib
import json
from datetime import date
from pathlib import Path

import pytest
from pydantic import ValidationError
from src.week5_pipeline import (Fact, INPUTS, REQUIRED, adapt, allocate_temp_id,
                                deduplicate, read_inputs, temporal_status, load_temp_registry, save_temp_registry)


def legacy(source='1'):
    return {'fact_id':'fixture-1','source_id':source,'domain':'hành chính','label':'New_candidate',
            'subject':'xã Độc Lập, cũ','subject_qid':'','relation':'thuộc','object':'tỉnh Hà Nội',
            'object_qid':'','effective_date':'2025-06-16','passed_date':'2025-06-16',
            'doc_url':'https://example.org/a','quote':'Nguồn nói: "Độc Lập, Hà Nội".',
            'check_result':'not_checked'}


def candidate(source='1'):
    return adapt(legacy(source), 'source1_parent' if source=='1' else 'source2_origin', 2, 'fixture.csv')


def verified_entity(f, **updates):
    values=f.model_dump(); values.update(subject_qid='Q1',object_qid='Q2',
        subject_identity_status='verified',object_identity_status='verified',
        relation_identity_status='verified',time_identity='2025')
    values.update(updates)
    return Fact.model_validate(values)


def test_schema_and_unverified_mapping():
    f=candidate()
    assert all(name in f.model_dump() for name in REQUIRED)
    assert f.label=='New' and f.label_status=='provisional' and f.check_result=='not_checked'
    assert f.effective_date is None and f.document_effective_date==date(2025,6,16)
    assert temporal_status(f)=='unknown' and f.provenance[0]['original_row']['subject']==f.subject
    assert f.subject_qid is None and f.object_qid is None


def test_source_2_unicode_csv_and_invalid_row_preserved(tmp_path):
    for key,(filename,source) in INPUTS.items():
        rows=[legacy(source)]
        if key=='source2_origin': rows.append({**legacy(source),'label':'invalid'})
        with (tmp_path/filename).open('w',encoding='utf-8-sig',newline='') as stream:
            w=csv.DictWriter(stream,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in tmp_path.iterdir()}
    facts,errors,stats=read_inputs(tmp_path)
    facts2,errors2,stats2=read_inputs(tmp_path)
    assert len(facts)==3 and len(errors)==1 and errors==errors2 and stats==stats2
    assert errors[0]['raw']['label']=='invalid' and 'unknown provisional label' in errors[0]['error']
    assert any(f.source_id=='2' and 'Độc Lập, cũ' in f.subject for f in facts)
    assert facts[0].quote=='Nguồn nói: "Độc Lập, Hà Nội".'
    assert before=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in tmp_path.iterdir()}


def test_literal_date_no_qid_and_iso_validation():
    d=candidate().model_dump();d.update(object='2025-06-01',object_type='date',object_identity_status='verified')
    assert Fact.model_validate(d).object_qid is None
    with pytest.raises(ValidationError): Fact.model_validate({**d,'object_qid':'Q8'})
    with pytest.raises(ValidationError): Fact.model_validate({**d,'object':'20250601'})
    with pytest.raises(ValidationError): Fact.model_validate({**d,'effective_date':'20250101'})
    with pytest.raises(ValidationError): Fact.model_validate({**d,'subject_qid':'VN-NEW-0001'})


def test_temporary_registry_stable_and_separate(tmp_path):
    registry={}; a=allocate_temp_id(registry,'nghị quyết 1/xã cũ','văn bản điều 1')
    b=allocate_temp_id(registry,'nghị quyết 1/xã mới','văn bản điều 2')
    path=tmp_path/'registry.json'; save_temp_registry(path,registry)
    saved=load_temp_registry(path)
    with pytest.raises(FileExistsError): save_temp_registry(path,registry)
    assert a=='VN-NEW-0001' and b=='VN-NEW-0002'
    assert allocate_temp_id(saved,'nghị quyết 1/xã cũ','nguồn bổ sung')==a
    with pytest.raises(ValueError): allocate_temp_id(saved,'','')


@pytest.mark.parametrize(('label','event','expected'),[
    ('New','2025-01-01','verified'),('New','2025-12-31','verified'),
    ('New','2024-12-31','inconsistent'),('New','2026-01-01','inconsistent'),
    ('KG-new','2024-12-31','verified'),('KG-new','2025-01-01','inconsistent')])
def test_temporal_new_kg(label,event,expected):
    d=candidate().model_dump();d.update(label=label,event_date=event,t1_statement_status='absent',t1_evidence='revision',event_evidence='source')
    assert temporal_status(Fact.model_validate(d))==expected


def test_updated_intermediate_and_bounds():
    d=candidate().model_dump();d.update(label='Updated',old_value='người cũ',object='người mới',
       intermediate_values=['người ở giữa'],effective_date='2025-10-25',t1_evidence='nguồn cũ',t2_evidence='nguồn mới',
       same_subject_relation_verified=True,single_valued_verified=True)
    f=Fact.model_validate(d);assert temporal_status(f)=='verified' and f.object=='người mới'
    assert f.intermediate_values==['người ở giữa']
    assert temporal_status(Fact.model_validate({**d,'effective_date':'2026-01-01'}))=='inconsistent'
    assert temporal_status(Fact.model_validate({**d,'effective_date':'2024-12-31'}))=='inconsistent'
    assert temporal_status(Fact.model_validate({**d,'single_valued_verified':False}))=='unknown'
    with pytest.raises(ValidationError): Fact.model_validate({**d,'label':'New'})


def test_cross_source_dedup_provenance_and_different_identity():
    a=verified_entity(candidate()); b=verified_entity(candidate('2'))
    merged,stats=deduplicate([a,b]);assert len(merged)==1 and stats['merged_cross_source']==1
    assert {x['source_id'] for x in merged[0].provenance}=={'1','2'}
    other=verified_entity(candidate(),subject_qid='Q3')
    kept,stats=deduplicate([a,other]);assert len(kept)==2
    unresolved,stats=deduplicate([candidate(),candidate()]);assert len(unresolved)==2 and stats['identity_or_conflict_unresolved']==2
    diff_label=verified_entity(candidate(),label='KG-new')
    assert len(deduplicate([a,diff_label])[0])==2


def test_pass_cannot_be_claimed_on_import():
    d=candidate().model_dump();d.update(check_result='pass')
    with pytest.raises(ValidationError): Fact.model_validate(d)
    with pytest.raises(ValidationError): Fact.model_validate({**d,'check_result':'fail','fail_reason':None})



def test_csv_parse_error_is_reported(tmp_path):
    for _, (filename,source) in INPUTS.items():
        with (tmp_path/filename).open('w',encoding='utf-8-sig',newline='') as stream:
            w=csv.DictWriter(stream,fieldnames=legacy(source)); w.writeheader()
            if source=='2': stream.write('"unterminated')
            else: w.writerow(legacy(source))
    facts,errors,stats=read_inputs(tmp_path)
    assert len(facts)==2 and len(errors)==1
    assert stats['source2_origin']['complete_read'] is False
    assert 'CSV parse error' in errors[0]['error']


def test_conflicting_historical_status_cannot_merge():
    a=verified_entity(candidate())
    values=a.model_dump(); values['t1_statement_status']='present'
    b=Fact.model_validate(values)
    result,stats=deduplicate([a,b])
    assert len(result)==2 and stats['identity_or_conflict_unresolved']==1


def test_cli_new_run_and_no_overwrite(tmp_path,monkeypatch,capsys):
    import src.week5_pipeline as pipeline
    input_dir=tmp_path/'data/week5/work'; input_dir.mkdir(parents=True)
    for _,(name,source) in INPUTS.items():
        with (input_dir/name).open('w',encoding='utf-8-sig',newline='') as stream:
            w=csv.DictWriter(stream,fieldnames=legacy(source));w.writeheader();w.writerow(legacy(source))
    before={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in input_dir.iterdir()}
    monkeypatch.setattr(pipeline,'ROOT',tmp_path)
    monkeypatch.setattr('sys.argv',['week5_pipeline','--run-id','isolated'])
    pipeline.main(); output=tmp_path/'data/week5/runs/isolated/facts.jsonl'
    original=output.read_bytes()
    with pytest.raises(FileExistsError): pipeline.main()
    assert output.read_bytes()==original
    assert before=={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in input_dir.iterdir()}

