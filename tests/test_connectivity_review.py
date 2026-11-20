from src.connectivity import connectivity
from src.review_queue import potential_conflicts
from src.schemas import KnowledgeFact


def fact(i, a, b, rel="P1", value=None):
    return KnowledgeFact(fact_id=str(i), subject_id=a, subject_vi=a, relation_id=rel, relation_vi=rel,
        object_id=b, object_vi=b or "date", original_object_value=value, statement_id=str(i))


def test_graph_simple_paths_and_shortcut():
    fs = [fact(1,"Q1","Q2"),fact(2,"Q2","Q3"),fact(3,"Q1","Q3"),fact(4,"Q3","Q1")]
    result=connectivity(fs)
    assert result["unique_entities"] == 3 and result["weak_components"] == 1
    assert result["directed_simple_paths"]["2"] == 3
    assert result["direct_shortcut_paths"]["2"] == 1
    assert result["directed_simple_paths"]["3"] == 0


def test_dates_are_flagged_not_selected():
    fs = [fact(1,"Q1",None,"P569",{"time":"1765", "precision":9, "calendarmodel":"Q1"}),
          fact(2,"Q1",None,"P569",{"time":"1766", "precision":9, "calendarmodel":"Q1"})]
    assert potential_conflicts(fs) == {"Q1/P569":["1","2"]}

