"""Research heuristics, not factual or semantic verification."""
from src.relation_semantics import lookup


def classify(chain, multiple_answers=False):
    rel=tuple(chain.relation_path)
    notes=[]
    if any(lookup(p) is None for p in rel):
        return 'NEEDS_EXPERT_REVIEW',['unsupported property']
    if chain.structural_shortcut: notes.append('structural shortcut; semantic equivalence unknown')
    if multiple_answers: notes.append('multiple observed answers for start and property sequence')
    if len(rel)>1 and len(set(rel))==1: notes.append('repeated property sequence')
    if rel in {('P50','P19'),('P50','P20'),('P50','P569'),('P50','P570')} and not multiple_answers:
        return 'SEMANTICALLY_PLAUSIBLE', notes
    return 'SEMANTICALLY_AMBIGUOUS',notes or ['composition and intermediate necessity require review']
