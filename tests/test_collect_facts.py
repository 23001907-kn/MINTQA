from src.collect_facts import parse_statement


def label(s):
    return {"vi": {"language": "vi", "value": s}}


def test_statement_preserves_provenance_and_literal():
    entities = {"Q1": {"labels":label("Hà Nội"), "sitelinks":{"viwiki":{"title":"Hà Nội"}}}, "P569":{"labels":label("ngày sinh")}}
    statement = {"id":"Q1$ABC", "rank":"normal", "mainsnak":{"snaktype":"value", "datatype":"time", "datavalue":{"value":{"time":"+1945-01-01T00:00:00Z", "precision":9}}}, "references":[{"hash":"abc"}]}
    fact, error = parse_statement("Q1", "P569", statement, entities, "history", "2024-01-01T00:00:00Z")
    assert error is None and fact.object_id is None and fact.original_object_value["precision"] == 9
    assert fact.evidence_status == "unverified" and fact.references == [{"hash":"abc"}]
    statement["rank"] = "deprecated"
    assert parse_statement("Q1", "P569", statement, entities, "history", "2024-01-01T00:00:00Z")[1] == "deprecated_or_invalid_rank"


def test_temporal_qualifier_and_missing_label():
    statement = {"rank":"normal", "mainsnak":{"snaktype":"value", "datatype":"wikibase-item", "datavalue":{"value":{"id":"Q2"}}}}
    assert parse_statement("Q1", "P17", statement, {}, "history", "2024-01-01T00:00:00Z")[1] == "missing_vietnamese_label"
    assert parse_statement("Q1", "P50", statement, {}, "history", "2024-01-01T00:00:00Z")[1] == "missing_vietnamese_label"
