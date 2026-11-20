"""Offline deterministic QA draft generation; no approval or release."""
from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator
from src.schemas import QASample


class QADraft(BaseModel):
    model_config = ConfigDict(extra='forbid')
    sample_id: str
    question: str
    answer: str
    hop_count: Literal[2, 3]
    chain_id: str
    ordered_fact_ids: list[str]
    subquestions: list[str]
    intermediate_answers: list[str]
    final_answer_id_or_literal: dict
    evidence_references: list[dict]
    evidence_status: list[str]
    fact_validation_status: str
    semantic_validation_status: str
    temporal_status: str
    answer_ambiguity_status: str
    warning_reasons: list[str]
    relation_path: list[str]
    entity_path: list[str]
    source_lineage: dict
    review_status: Literal['DRAFT_UNVERIFIED'] = 'DRAFT_UNVERIFIED'
    gold_eligible: Literal[False] = False
    released: Literal[False] = False

    @model_validator(mode='after')
    def validate_path(self):
        n = self.hop_count
        if any(len(x) != n for x in (self.ordered_fact_ids, self.subquestions, self.intermediate_answers, self.evidence_status, self.relation_path)):
            raise ValueError('each hop needs a fact, question, answer, evidence status and relation')
        if len(self.entity_path) != n + 1 or self.intermediate_answers[-1] != self.answer:
            raise ValueError('answer or entity path inconsistent')
        if self.final_answer_id_or_literal.get('kind') not in {'entity', 'literal'} or not self.final_answer_id_or_literal.get('value'):
            raise ValueError('answer must have explicit entity or literal value')
        if self.final_answer_id_or_literal['value'] != self.entity_path[-1]:
            raise ValueError('terminal answer must match path')
        return self

    def to_pending_sample(self):
        """Return a pending QA projection AND the complete draft metadata; never release."""
        ident = self.final_answer_id_or_literal
        sample = QASample(sample_id=self.sample_id, question_vi=self.question,
            answer_id=ident['value'] if ident['kind']=='entity' else None,
            answer_vi=self.answer, num_hops=self.hop_count, chain_id=self.chain_id,
            subquestions_vi=self.subquestions, subanswers=self.intermediate_answers,
            evidence_urls=[r['source_url'] for r in self.evidence_references if r.get('source_url')],
            review_status='pending')
        return sample, self.model_dump(mode='json')


# Only explicit compositions; no assumption that every property sequence is sensible.
PATTERNS = {
    ('P50','P20'): ('Tác giả của {start} mất ở đâu?', ['Ai là tác giả của {s}?', '{s} mất ở đâu?']),
    ('P131','P36'): ('Trung tâm hành chính của đơn vị hành chính chứa {start} là gì?', ['Đơn vị hành chính chứa {s} là gì?', 'Trung tâm hành chính của {s} là gì?']),
    ('P131','P30'): ('Đơn vị hành chính chứa {start} thuộc châu lục nào?', ['Đơn vị hành chính chứa {s} là gì?', '{s} thuộc châu lục nào?']),
    ('P50','P20','P17'): ('Nơi mất của tác giả {start} thuộc quốc gia nào?', ['Ai là tác giả của {s}?', '{s} mất ở đâu?', '{s} thuộc quốc gia nào?']),
}


def assess(chain, facts, conflicts, evidence):
    """Return primary rejection, warnings, or a validated draft with recorded uncertainty."""
    ids=chain.get('fact_ids',[]); path=chain.get('entity_path',[]); rel=chain.get('relation_path',[]); n=chain.get('num_hops')
    if n not in (2,3) or len(ids)!=n or len(set(ids))!=n or len(path)!=n+1 or len(rel)!=n or any(i not in facts for i in ids):
        return 'invalid_reference_or_path', None
    fs=[facts[i] for i in ids]
    for i,f in enumerate(fs):
        obj=f.object_id or f.object_vi
        if f.subject_id!=path[i] or obj!=path[i+1] or f.relation_id!=rel[i] or (f.object_id is None and i<n-1):
            return 'invalid_direction_or_endpoint', None
    if chain.get('answer_entity_id') != fs[-1].object_id:
        return 'invalid_direction_or_endpoint', None
    if any(i in conflicts for i in ids) or chain.get('conflicting_fact_ids') or chain.get('review_status')=='CONFLICTED':
        return 'known_contradiction', None
    if not all(f.subject_vi and f.object_vi for f in fs): return 'missing_vietnamese_label', None
    if chain.get('structural_shortcut'): return 'structural_shortcut', None
    if tuple(rel) not in PATTERNS: return 'unsupported_composition_or_template', None
    if chain.get('temporal_compatibility') == 'INCOMPATIBLE': return 'temporal_incompatibility', None
    if any(f.object_vi.casefold() in fs[0].subject_vi.casefold() for f in fs): return 'answer_or_intermediate_revealed', None
    pattern,subs=PATTERNS[tuple(rel)]
    refs=[]; statuses=[]
    for f in fs:
        e=evidence.get(f.fact_id)
        statuses.append(e.get('evidence_status','NO_EVIDENCE') if e else 'NO_EVIDENCE')
        if e: refs.append({k:e.get(k) for k in ('evidence_id','fact_id','source_url','source_revision_id','evidence_location','evidence_passage','source_content_hash')})
    warnings=[]
    if any(s!='RELATION_SUPPORT_CANDIDATE' for s in statuses): warnings.append('INSUFFICIENT_OR_AMBIGUOUS_EVIDENCE')
    if chain.get('possible_multiple_answers'): warnings.append('MULTIPLE_OBSERVED_ANSWERS')
    if chain.get('temporal_compatibility') not in ('NOT_REQUIRED','COMPATIBLE'): warnings.append('TEMPORAL_CONTEXT_UNKNOWN')
    warnings.append('ANSWER_UNIQUENESS_NOT_ESTABLISHED')
    draft=QADraft(sample_id='draft04b_'+chain['chain_id'].removeprefix('chain_'), question=pattern.format(start=fs[0].subject_vi),
        answer=fs[-1].object_vi, hop_count=n, chain_id=chain['chain_id'], ordered_fact_ids=ids,
        subquestions=[t.format(s=f.subject_vi) for t,f in zip(subs,fs)], intermediate_answers=[f.object_vi for f in fs],
        final_answer_id_or_literal={'kind':'entity' if fs[-1].object_id else 'literal','value':fs[-1].object_id or fs[-1].object_vi},
        evidence_references=refs,evidence_status=statuses, fact_validation_status='UNVERIFIED',
        semantic_validation_status='TEMPLATE_PLAUSIBLE_NEEDS_HUMAN_REVIEW', temporal_status=chain.get('temporal_compatibility','UNKNOWN'),
        answer_ambiguity_status='MULTIPLE_OBSERVED' if chain.get('possible_multiple_answers') else 'UNKNOWN_INCOMPLETE_GRAPH',
        warning_reasons=warnings,relation_path=rel,entity_path=path,
        source_lineage={'facts_file':'data/processed/runs/20261119T100153-03bc7f32/facts.csv','chains_file':'data/candidates/chain_candidates_03b.jsonl','evidence_file':'data/processed/evidence_index_03d.jsonl'})
    return None,draft
