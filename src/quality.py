"""Checks and stratified selection for research review, not approval."""
from collections import defaultdict
from src.schemas import KnowledgeFact


def check_facts(facts: list[KnowledgeFact]) -> None:
    ids=set()
    for f in facts:
        if f.fact_id in ids:
            raise ValueError('duplicate fact ID')
        ids.add(f.fact_id)
        if not f.statement_id or not f.source_url or not f.retrieved_at:
            raise ValueError('missing provenance')
        if f.evidence_status == 'verified' and not f.verification_provenance:
            raise ValueError('verified evidence missing verification provenance')
        if f.qa_eligible:
            raise ValueError('automatic QA eligibility is not supported')


def review_sample(facts: list[KnowledgeFact], limit: int = 20) -> list[KnowledgeFact]:
    groups=defaultdict(list)
    for f in facts:
        groups[f.domain or 'unknown'].append(f)
    for group in groups.values():
        group.sort(key=lambda f:(f.temporal_class != 'CONFLICTED', f.temporal_class != 'TEMPORAL_CONTEXT_UNKNOWN', f.fact_id))
    result=[]
    while len(result)<limit and any(groups.values()):
        for domain in sorted(groups):
            if groups[domain] and len(result)<limit:
                result.append(groups[domain].pop(0))
    return result
