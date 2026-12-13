"""Week 5 candidate normalization. No network calls and no source file mutation.

Run: python -m src.week5_pipeline --run-id <new-run-id>
Outputs are written only to a newly created data/week5/runs/<run-id>.
A parsed candidate is not an accepted or verified research fact.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from src.deduplicate import fact_id as stable_fact_id

ROOT = Path(__file__).resolve().parents[1]
T1, T2 = date(2024, 12, 31), date(2025, 12, 31)
REQUIRED = ('fact_id','source_id','domain','relation','label','subject','subject_qid',
            'object','object_qid','old_value','effective_date','passed_date','doc_url',
            'intermediate_values','quote','access_date','label_source','in_sample',
            'check_result','fail_reason')
INPUTS = {
    'source1_parent': ('source1_parent_candidates.csv','1'),
    'source1_origin': ('source1_origin_candidates.csv','1'),
    'source2_origin': ('source2_origin_candidates.csv','2'),
}
QID = re.compile(r'^Q[1-9][0-9]*$')
TEMP_ID = re.compile(r'^VN-NEW-[0-9]{4,}$')

class Fact(BaseModel):
    model_config = ConfigDict(extra='forbid')
    fact_id: str = Field(min_length=1)
    source_id: Literal['1','2','3','4','5','6','7']
    domain: Literal['hành chính','nhân sự','tổ chức','văn hóa','thể thao','doanh nghiệp']
    relation: str = Field(min_length=1)
    label: Literal['New','Updated','KG-new']
    subject: str = Field(min_length=1)
    subject_qid: str | None
    object: str = Field(min_length=1)
    object_qid: str | None
    old_value: str | None
    effective_date: date | None
    passed_date: date | None
    doc_url: str | None
    intermediate_values: list[str]
    quote: str | None
    access_date: date | None
    label_source: Literal['official_doc','wikidata','news'] | None
    in_sample: bool | None
    check_result: Literal['not_checked','pass','fail']
    fail_reason: str | None
    # Distinguish a claim from a verified label and retain unverified source dates.
    label_status: Literal['provisional','verified'] = 'provisional'
    object_type: Literal['entity','date','literal','unknown'] = 'unknown'
    subject_temp_id: str | None = None
    object_temp_id: str | None = None
    subject_identity_status: Literal['unknown','suggested','verified'] = 'unknown'
    object_identity_status: Literal['unknown','suggested','verified'] = 'unknown'
    relation_identity_status: Literal['unknown','verified'] = 'unknown'
    old_value_identity: str | None = None
    time_identity: str | None = None
    event_date: date | None = None
    t1_statement_status: Literal['present','absent','unknown'] = 'unknown'
    t1_evidence: str | None = None
    t2_evidence: str | None = None
    event_evidence: str | None = None
    single_valued_verified: bool = False
    same_subject_relation_verified: bool = False
    document_effective_date: date | None = None
    operation_date: date | None = None
    original_row_id: str
    input_file: str
    input_row: int = Field(ge=2)
    provenance: list[dict] = Field(min_length=1)
    review_reasons: list[str] = Field(default_factory=list)
    review_checks: dict[str, bool] = Field(default_factory=dict)

    @field_validator('passed_date','effective_date','access_date','event_date','document_effective_date','operation_date', mode='before')
    @classmethod
    def iso_dates(cls, value):
        if isinstance(value, str) and not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
            raise ValueError('date must use ISO YYYY-MM-DD')
        return value

    @field_validator('subject_qid','object_qid')
    @classmethod
    def valid_qid(cls, value):
        if value is not None and not QID.fullmatch(value):
            raise ValueError('QID must match Q followed by a positive integer')
        return value

    @field_validator('subject_temp_id','object_temp_id')
    @classmethod
    def valid_temp(cls, value):
        if value is not None and not TEMP_ID.fullmatch(value):
            raise ValueError('invalid temporary entity ID')
        return value

    @model_validator(mode='after')
    def consistency(self):
        if self.label != 'Updated' and (self.old_value is not None or self.intermediate_values):
            raise ValueError('old_value and intermediate_values require Updated')
        if (self.subject_qid and self.subject_temp_id) or (self.object_qid and self.object_temp_id):
            raise ValueError('QID and temporary ID cannot both identify the same entity')
        if self.subject_identity_status == 'verified' and not (self.subject_qid or self.subject_temp_id):
            raise ValueError('verified subject requires an identity')
        if self.object_identity_status == 'verified' and self.object_type == 'entity' and not (self.object_qid or self.object_temp_id):
            raise ValueError('verified entity object requires an identity')
        if self.object_type in ('date','literal') and (self.object_qid or self.object_temp_id):
            raise ValueError('literal objects cannot have entity IDs')
        if self.object_type == 'date':
            if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', self.object):
                raise ValueError('date object must be ISO YYYY-MM-DD')
            try: date.fromisoformat(self.object)
            except ValueError: raise ValueError('date object must be ISO YYYY-MM-DD')
        if self.check_result == 'fail' and not self.fail_reason:
            raise ValueError('failed review requires fail_reason')
        if self.check_result != 'fail' and self.fail_reason:
            raise ValueError('fail_reason is reserved for failed review')
        if self.label_status == 'verified' and temporal_status(self) != 'verified':
            raise ValueError('verified label requires temporal evidence')
        if self.check_result == 'pass':
            required_checks = {'triple','temporal','identity','unique_answer'}
            if (self.label_status != 'verified' or self.review_reasons or
                self.subject_identity_status != 'verified' or self.object_identity_status != 'verified' or
                not all(self.review_checks.get(k) is True for k in required_checks)):
                raise ValueError('pass requires verified evidence, identities and applicable review checks')
        return self


def temporal_status(f: Fact) -> str:
    """Evidence gates; lack of information is UNKNOWN, never an inferred New."""
    if f.label in ('New','KG-new'):
        if f.event_date is None or f.t1_statement_status == 'unknown' or not f.t1_evidence or not f.event_evidence:
            return 'unknown'
        if f.t1_statement_status != 'absent': return 'inconsistent'
        if f.label == 'New': return 'verified' if T1 < f.event_date <= T2 else 'inconsistent'
        return 'verified' if f.event_date <= T1 else 'inconsistent'
    if not (f.old_value and f.effective_date and f.t1_evidence and f.t2_evidence
            and f.same_subject_relation_verified and f.single_valued_verified):
        return 'unknown'
    if f.old_value == f.object or not T1 < f.effective_date <= T2: return 'inconsistent'
    return 'verified'


def allocate_temp_id(registry: dict[str, dict], identity_key: str, evidence: str) -> str:
    """Allocate via persisted registry; caller must persist and reuse the registry.

    identity_key is a human-resolved, source-specific identity, not a bare name.
    """
    if not identity_key or not evidence or len(identity_key.strip()) < 3:
        raise ValueError('resolved identity key and evidence are required')
    if identity_key in registry:
        return registry[identity_key]['id']
    ids = [int(x['id'].removeprefix('VN-NEW-')) for x in registry.values()]
    identifier = f'VN-NEW-{max(ids, default=0)+1:04d}'
    registry[identity_key] = {'id':identifier, 'evidence':evidence}
    return identifier


def load_temp_registry(path: Path) -> dict[str, dict]:
    """Load a prior immutable run's registry for stable sequential allocation."""
    with path.open('r', encoding='utf8') as stream:
        registry = json.load(stream)
    if not isinstance(registry, dict):
        raise ValueError('registry must be a mapping')
    ids = []
    for key, value in registry.items():
        if (not isinstance(key, str) or not key or not isinstance(value, dict)
                or not isinstance(value.get('id'), str) or not TEMP_ID.fullmatch(value['id'])
                or not isinstance(value.get('evidence'), str) or not value['evidence']):
            raise ValueError('invalid registry entry')
        ids.append(value['id'])
    if len(ids) != len(set(ids)):
        raise ValueError('temporary IDs must not be reused')
    return registry


def save_temp_registry(path: Path, registry: dict[str, dict]) -> None:
    """Save only to a new file; existing registries are never overwritten."""
    with path.open('x', encoding='utf8') as stream:
        json.dump(registry, stream, ensure_ascii=False, indent=2)

def _null(value):
    return None if value is None or not str(value).strip() or str(value).strip().upper() in ('NA','NULL') else str(value)


def adapt(row: dict, dataset: str, input_row: int, filename: str) -> Fact:
    if dataset not in INPUTS: raise ValueError('unknown input adapter')
    if None in row: raise ValueError('unexpected extra CSV fields')
    needed = {'fact_id','source_id','domain','relation','label','subject','subject_qid','object','object_qid','effective_date','passed_date','doc_url','quote','check_result'}
    missing = sorted(needed - row.keys())
    if missing: raise ValueError('missing columns: ' + ', '.join(missing))
    if row['source_id'] != INPUTS[dataset][1]: raise ValueError('source_id does not match input')
    label_map={'New_candidate':'New','Updated_candidate':'Updated','KG-new_candidate':'KG-new'}
    label=label_map.get(row['label'])
    if not label: raise ValueError('unknown provisional label: '+row['label'])
    if row['check_result'] != 'not_checked': raise ValueError('adapter only accepts unreviewed input rows')
    if _null(row.get('old_value')) or _null(row.get('intermediate_values')):
        raise ValueError('legacy nonempty old/intermediate value needs explicit mapping')
    prov={'source_id':row['source_id'],'input_file':filename,'input_row':input_row,
          'original_row_id':row['fact_id'],'doc_url':_null(row.get('doc_url')),
          'quote':_null(row.get('quote')),'legacy_label':row['label'],
          'legacy_label_source':_null(row.get('label_source')),
          'extraction':_null(row.get('extraction')),'source_clause':_null(row.get('source_clause')),'original_row':dict(row)}
    return Fact(fact_id=row['fact_id'],source_id=row['source_id'],domain=row['domain'],
        relation=row['relation'],label=label,subject=row['subject'],subject_qid=_null(row['subject_qid']),
        object=row['object'],object_qid=_null(row['object_qid']),old_value=None,effective_date=None,
        passed_date=_null(row['passed_date']),doc_url=_null(row['doc_url']),intermediate_values=[],
        quote=_null(row['quote']),access_date=None,label_source=_null(row.get('label_source')),
        in_sample=None,check_result='not_checked',fail_reason=None,object_type='entity',
        document_effective_date=_null(row['effective_date']),operation_date=_null(row.get('operation_date')),
        original_row_id=row['fact_id'],input_file=filename,input_row=input_row,provenance=[prov],
        review_reasons=['identity_unverified','temporal_evidence_missing','fact_effective_date_unverified','source_fact_unreviewed'])


def identity_key(f: Fact):
    """Only fully resolved identities, verified predicate and time are mergeable."""
    if f.subject_identity_status != 'verified' or f.object_identity_status != 'verified' or f.relation_identity_status != 'verified': return None
    if not f.subject_qid and not f.subject_temp_id: return None
    if f.object_type == 'entity':
        if not f.object_qid and not f.object_temp_id: return None
        obj={'type':'entity','id':f.object_qid or f.object_temp_id}
    elif f.object_type in ('date','literal'): obj={'type':f.object_type,'value':f.object}
    else: return None
    if not f.time_identity: return None
    if f.label == 'Updated' and not f.old_value_identity: return None
    return stable_fact_id(f.subject_qid or f.subject_temp_id, f.relation, obj,
                          {'label':f.label,'time_identity':f.time_identity,'old_value_identity':f.old_value_identity,'label_status':f.label_status})


def deduplicate(facts: list[Fact]):
    """Conservative merges; unresolved identities stay as independent rows."""
    result=[]; index={}; cross=0; exact=0; unresolved=0
    for f in facts:
        key=identity_key(f)
        if key is None:
            unresolved+=1; result.append(f.model_copy(deep=True)); continue
        if key not in index:
            index[key]=len(result); result.append(f.model_copy(deep=True)); continue
        old=result[index[key]]
        # Keep conflicting review states separate; do not lose conditions/provenance.
        if (old.check_result,old.fail_reason,old.review_reasons,old.t1_evidence,old.t2_evidence,old.event_evidence,old.event_date,old.effective_date,old.intermediate_values,old.review_checks,old.t1_statement_status,old.single_valued_verified,old.same_subject_relation_verified) != (f.check_result,f.fail_reason,f.review_reasons,f.t1_evidence,f.t2_evidence,f.event_evidence,f.event_date,f.effective_date,f.intermediate_values,f.review_checks,f.t1_statement_status,f.single_valued_verified,f.same_subject_relation_verified):
            result.append(f.model_copy(deep=True)); unresolved+=1; continue
        if old.source_id != f.source_id: cross+=1
        else: exact+=1
        old.provenance.extend(f.provenance)
    return result, {'input':len(facts),'retained':len(result),'merged_same_source':exact,'merged_cross_source':cross,'identity_or_conflict_unresolved':unresolved,'source_allocation':'unresolved: merged facts may cite multiple sources'}


def read_inputs(input_dir: Path):
    facts=[]; errors=[]; summary={}
    for dataset,(filename,_) in INPUTS.items():
        path=input_dir/filename; input_hash=hashlib.sha256(path.read_bytes()).hexdigest()
        total=accepted=0; file_errors=[]
        try:
            with path.open('r',encoding='utf-8-sig',newline='') as stream:
                reader=csv.DictReader(stream,strict=True)
                if not reader.fieldnames or len(reader.fieldnames)!=len(set(reader.fieldnames)):
                    raise ValueError('missing or duplicate header')
                while True:
                    try: row=next(reader)
                    except StopIteration: break
                    except csv.Error as exc:
                        file_errors.append({'input_file':filename,'row':reader.line_num,'error':'CSV parse error: '+str(exc)}); break
                    total+=1
                    try:
                        facts.append(adapt(row,dataset,reader.line_num,filename)); accepted+=1
                    except (ValueError,TypeError) as exc:
                        errors.append({'input_file':filename,'row':reader.line_num,'original_row_id':row.get('fact_id'),'error':str(exc),'raw':row})
        except (UnicodeError,csv.Error,ValueError) as exc:
            file_errors.append({'input_file':filename,'row':None,'error':str(exc)})
        errors.extend(file_errors)
        summary[dataset]={'input_rows_read':total,'parsed':accepted,'row_errors':total-accepted,'file_errors':len(file_errors),'needs_review':accepted,'sha256':input_hash,'complete_read':not file_errors}
    return facts,errors,summary


def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--run-id',required=True)
    args=parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}',args.run_id): parser.error('invalid run ID')
    input_dir=ROOT/'data/week5/work'; runs=ROOT/'data/week5/runs'; runs.mkdir(parents=True,exist_ok=True)
    output=runs/args.run_id
    output.mkdir(exist_ok=False)  # Never overwrite a prior run, including symlinks.
    facts,errors,summary=read_inputs(input_dir); unique,stats=deduplicate(facts)
    # Exclusive create also prevents overwrites if an output unexpectedly exists.
    for name,items in [('facts.jsonl',facts),('deduplicated.jsonl',unique),('errors.jsonl',errors)]:
        with (output/name).open('x',encoding='utf8',newline='\n') as f:
            for item in items:
                payload=item.model_dump(mode='json') if isinstance(item,Fact) else item
                f.write(json.dumps(payload,ensure_ascii=False)+'\n')
    manifest={'inputs':summary,'dedup':stats,'parse_errors':len(errors),'label_unverified':sum(x.label_status!='verified' for x in facts),'research_validity':'unverified candidates; not benchmark-eligible','complete_read':all(x['complete_read'] for x in summary.values())}
    with (output/'manifest.json').open('x',encoding='utf8') as f: json.dump(manifest,f,ensure_ascii=False,indent=2)
    print(json.dumps(manifest,ensure_ascii=False,indent=2))
    if errors: raise SystemExit(1)

if __name__=='__main__': main()




