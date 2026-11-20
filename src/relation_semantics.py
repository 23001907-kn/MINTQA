"""Research registry; semantics sourced from Wikidata property pages.

Composition assumptions are conservative local research rules, not Wikidata claims.
"""
_MEANINGS={
 'P50':('author','authorship','literature'), 'P19':('place of birth','life_event','history'),
 'P20':('place of death','life_event','history'), 'P17':('country','administrative','geography'),
 'P131':('located in the administrative territorial entity','administrative','geography'),
 'P150':('contains the administrative territorial entity','administrative','geography'),
 'P36':('capital','administrative','geography'), 'P30':('continent','location','geography'),
 'P569':('date of birth','life_event','history'), 'P570':('date of death','life_event','history')}
REGISTRY={pid:{'property_id':pid,'meaning':v[0],'category':v[1],'domain_relevance':v[2],
 'definition_url':'https://www.wikidata.org/wiki/Property:'+pid,
 'vietnamese_label_source':'input Wikidata vi label','temporal_interpretation':'context dependent; review',
 'potential_ambiguity':'qualifiers and historical context require review',
 'answer_cardinality':'not assumed','composition_rules':'research rules only'} for pid,v in _MEANINGS.items()}


def lookup(pid):
    return REGISTRY.get(pid)

# Vietnamese labels observed in the preserved Phase 02C Wikidata response.
_VI_LABELS = {'P150': 'các phân khu hành chính', 'P17': 'quốc gia', 'P19': 'nơi sinh', 'P131': 'nằm trong phạm vi của khu vực hành chính', 'P569': 'ngày sinh', 'P36': 'trung tâm hành chính', 'P570': 'ngày mất', 'P30': 'lục địa', 'P20': 'nơi mất', 'P50': 'tác giả'}
for _pid, _label in _VI_LABELS.items():
    if _pid in REGISTRY: REGISTRY[_pid]["vietnamese_label"] = _label
