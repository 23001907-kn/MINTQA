"""Strict relation-pattern candidates, never automatic fact verification."""
import re
from src.evidence_index import make_index_entry


def extract_relation(fact,page,retrieved_at):
    entry=make_index_entry(fact,page,retrieved_at)
    entry.update(source_language='vi',relation_match_type='none',confidence_or_uncertainty='unverified',review_status='PENDING_REVIEW',warnings=[])
    if entry['evidence_status']=='SOURCE_LOCATED': entry['evidence_status']='NO_EVIDENCE'
    if entry['evidence_status']=='RELATION_SUPPORT_CANDIDATE':
        entry['relation_match_type']='exact_infobox_field_and_value'; return entry
    if not page or fact.relation_id!='P19' or not fact.subject_vi or not fact.object_vi: return entry
    # Narrow rule: explicit subject, birth verb, location preposition and object in the same source line.
    for number,line in enumerate(page['content'].splitlines(),1):
        text=re.sub(r'<ref\b[^>]*>.*?</ref>','',line,flags=re.IGNORECASE)
        low=text.casefold(); subject=fact.subject_vi.casefold(); obj=fact.object_vi.casefold()
        if subject in low and obj in low and re.search(r'\bsinh\b',low) and re.search(r'\bt\u1ea1i\b',low) and low.find(subject)<low.find('sinh')<low.find('t\u1ea1i')<low.find(obj) and 'kh\u00f4ng sinh' not in low:
            entry.update(evidence_passage=line,evidence_location=f'wikitext line {number}',
                         evidence_status='RELATION_SUPPORT_CANDIDATE',relation_match_type='subject_birth_at_object_prose',
                         confidence_or_uncertainty='explicit prose candidate; historical interpretation and contradictions require human review')
            for other_no, other in enumerate(page['content'].splitlines(),1):
                other_low=other.casefold(); marker=other_low.find('n\u01a1i sinh')
                near=other_low[max(0,marker-80):marker+80] if marker>=0 else ''
                if other_no != number and subject in other_low and marker>=0 and obj not in near:
                    entry['warnings'].append(f'possible conflicting birthplace mention at wikitext line {other_no}; inspect manually')
            return entry
    return entry
