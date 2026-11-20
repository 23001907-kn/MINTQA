"""Preliminary graph connectivity, without generating chain artifacts."""
from collections import Counter, defaultdict, deque
from src.schemas import KnowledgeFact


def connectivity(facts: list[KnowledgeFact]) -> dict:
    edges = [(f.subject_id, f.object_id) for f in facts if f.object_id is not None]
    # Count distinct graph edges; no implicit entity nodes for literal values.
    edges = sorted(set(edges))
    nodes = {n for edge in edges for n in edge}
    adjacency = defaultdict(set)
    undirected = defaultdict(set)
    for a, b in edges:
        adjacency[a].add(b)
        undirected[a].add(b)
        undirected[b].add(a)
    components = []
    remaining = set(nodes)
    while remaining:
        start = min(remaining)
        remaining.remove(start)
        comp, queue = {start}, deque([start])
        while queue:
            node = queue.popleft()
            for neighbour in undirected[node] & remaining:
                remaining.remove(neighbour)
                comp.add(neighbour)
                queue.append(neighbour)
        components.append(comp)
    counts = Counter()
    shortcuts = Counter()
    def walk(path):
        length = len(path) - 1
        if 2 <= length <= 4:
            counts[length] += 1
            if path[-1] in adjacency[path[0]]:
                shortcuts[length] += 1
        if length == 4:
            return
        for nxt in sorted(adjacency[path[-1]]):
            if nxt not in path:
                walk(path + [nxt])
    for node in sorted(nodes):
        walk([node])
    return {"unique_entities": len(nodes), "entity_edges": len(edges),
            "isolated_nodes": 0, "isolated_nodes_scope": "edge endpoints only; seed-only nodes are not available",
            "weak_components": len(components), "largest_weak_component": max(map(len, components), default=0),
            "degree_distribution": dict(sorted(Counter(len(undirected[n]) for n in nodes).items())),
            "directed_simple_paths": {str(i): counts[i] for i in (2,3,4)},
            "direct_shortcut_paths": {str(i): shortcuts[i] for i in (2,3,4)},
            "raw_paths": {str(i): counts[i] for i in (2,3,4)},
            "temporally_compatible_paths": {str(i): 0 for i in (2,3,4)},
            "temporally_unknown_paths": {str(i): counts[i] for i in (2,3,4)},
            "temporally_incompatible_paths": {str(i): 0 for i in (2,3,4)},
            "temporal_compatibility": "conservatively unknown for all paths; interval comparison is not implemented",
            "caution": "Preliminary topology only; no claims of valid reasoning chains."}
