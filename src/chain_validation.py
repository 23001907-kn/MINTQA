"""Structural checks for ordered fact paths."""
def validate_path(facts):
    if not facts: return 'empty'
    if len({f.fact_id for f in facts}) != len(facts): return 'repeated_fact'
    visited={facts[0].subject_id}
    for i,f in enumerate(facts):
        if i and (facts[i-1].object_id is None or facts[i-1].object_id != f.subject_id):
            return 'literal_intermediate' if facts[i-1].object_id is None else 'disconnected'
        if f.object_id is not None:
            if f.object_id in visited: return 'repeated_entity'
            visited.add(f.object_id)
    return None
