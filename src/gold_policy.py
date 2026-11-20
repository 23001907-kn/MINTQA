"""Gold decisions vs publishing: fail closed without a verified policy input."""
from src.eligibility_policy import evaluate_reviewed_chain


def eligibility(*, facts_approved, evidence_complete, chain_approved, historical_accepted,
                answer_identity_resolved, conflict_resolved, semantic_unambiguous, release_permitted=False):
    gold=evaluate_reviewed_chain(facts_approved=facts_approved,provenance_complete=evidence_complete,
        chain_approved=chain_approved,answer_acceptable=answer_identity_resolved,temporal_resolved=historical_accepted,
        no_disqualifying_ambiguity=conflict_resolved and semantic_unambiguous,release_permitted=True)
    return {'FACT_APPROVED':bool(facts_approved),'CHAIN_APPROVED':bool(chain_approved),
            'GOLD_ELIGIBLE':bool(gold),'RELEASED':bool(gold and release_permitted)}
