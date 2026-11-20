"""Conservative relation-aware temporal reasoning with explicit dependencies."""
from src.temporal_intervals import interval_compatibility


def bounds(fact):
    def get(pid):
        snaks=fact.qualifiers.get(pid,[])
        if len(snaks)!=1: return None
        return snaks[0].get('datavalue',{}).get('value')
    return get('P580'),get('P582')


def assess(facts, require_simultaneous=False):
    if not require_simultaneous or len(facts)<2: return 'UNKNOWN'
    states=[interval_compatibility(bounds(facts[i]),bounds(facts[j])) for i in range(len(facts)) for j in range(i+1,len(facts))]
    if 'INCOMPATIBLE' in states: return 'INCOMPATIBLE'
    return 'COMPATIBLE' if states and all(x=='COMPATIBLE' for x in states) else 'UNKNOWN'


def classify_chain(facts, simultaneous_required=False):
    sequence=tuple(f.relation_id for f in facts)
    deps=[f.fact_id for f in facts]
    if sequence in {('P50','P19'),('P50','P20'),('P50','P569'),('P50','P570')}:
        return {'status':'NOT_REQUIRED','rule':'authorship_to_life_event',
                'reason':'Authorship and a biographical event need not overlap in time; facts remain unverified.', 'dependencies':deps}
    if simultaneous_required:
        status=assess(facts,True)
        return {'status':status,'rule':'explicit_simultaneity','reason':'Compare supported complete date intervals only.', 'dependencies':deps}
    return {'status':'UNKNOWN','rule':'no_approved_temporal_rule',
            'reason':'No reviewed temporal composition rule or sufficient interval evidence.', 'dependencies':deps}
