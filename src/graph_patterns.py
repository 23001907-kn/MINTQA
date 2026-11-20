"""Property-sequence topology, separate from validated reasoning."""
from collections import Counter,defaultdict


def property_sequences(facts):
    outgoing=defaultdict(set)
    for f in facts:
        if f.object_id:
            outgoing[f.subject_id].add((f.object_id,f.relation_id))
    counts=Counter()
    def walk(nodes,props):
        if len(props)>=2:
            counts[' > '.join(props)]+=1
        if len(props)==4: return
        for target,pid in sorted(outgoing[nodes[-1]]):
            if target not in nodes: walk(nodes+[target],props+[pid])
    for node in sorted(outgoing): walk([node],[])
    return dict(counts.most_common(10))
