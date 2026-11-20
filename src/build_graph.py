"""Directed multigraph retaining full input facts and node metadata."""
from collections import defaultdict
from src.normalize import valid_qid


class FactGraph:
    def __init__(self, facts):
        self.facts={}; self.nodes={}; self.out=defaultdict(list)
        for f in facts:
            if f.fact_id in self.facts: raise ValueError('duplicate fact id')
            if not valid_qid(f.subject_id) or (f.object_id is not None and not valid_qid(f.object_id)):
                raise ValueError('entity IDs must be Wikidata QIDs')
            self.facts[f.fact_id]=f
            self.nodes.setdefault(f.subject_id,{'label_vi':f.subject_vi,'labels':f.subject_original_labels,'aliases':f.subject_aliases_vi})
            if f.object_id:
                self.nodes.setdefault(f.object_id,{'label_vi':f.object_vi,'labels':f.object_original_labels,'aliases':f.object_aliases_vi})
            self.out[f.subject_id].append(f)
        for edges in self.out.values(): edges.sort(key=lambda f:(f.relation_id,f.object_id or '',f.fact_id))

    def shortcut(self,start,end):
        return end is not None and any(f.object_id==end for f in self.out.get(start,[]))
