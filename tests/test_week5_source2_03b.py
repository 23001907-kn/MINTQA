import json
from pathlib import Path
import pytest
from scripts import week5_source2_03b as mod
from src.week5_pipeline import Fact, temporal_status,load_temp_registry,allocate_temp_id

def jlines(p):return [json.loads(s) for s in p.read_text(encoding="utf8").splitlines() if s]

def test_candidate_is_not_verified_and_reject_other_entity_types():
 row={"status":"ok","search":"Hà Nam","response":{"search":[{"id":"Q1","label":"Hà Nam","description":"tỉnh của Trung Hoa Dân Quốc"},{"id":"Q2","label":"Hà Nam","description":"tỉnh cũ thuộc vùng Đồng bằng sông Hồng của Việt Nam"},{"id":"Q3","label":"Hà Nam","description":"thành phố tỉnh lỵ thuộc tỉnh Hà Nam"}]}}
 assert [x["qid"] for x in mod.candidates(row)]==["Q2"]
 assert mod.candidates({"status":"error"})==[]

def test_area_conflict_requires_distinct_values_and_time_qualifiers():
 def claim(amount,key):return {"id":amount,"mainsnak":{"datavalue":{"value":{"amount":amount}}},"qualifiers":{key:[{"datavalue":{"value":{"time":"+2025-06-00T00:00:00Z"}}}]}}
 first=claim("+100","P582");second=claim("+200","P580")
 assert mod.dual_area({"claims":{"P2046":[first,second]}})
 assert mod.dual_area({"claims":{"P2046":[first,claim("+100","P580")]}}) is None
 assert mod.dual_area({"claims":{"P2046":[first]}}) is None

def test_api_error_is_recorded_as_error(tmp_path,monkeypatch):
 root=tmp_path;cfg=root/"configs/config.yaml";cfg.parent.mkdir();cfg.write_text("wikidata:\n  user_agent: Test/1\n  contact: https://example.org/operator\n",encoding="utf8")
 out=root/"run";out.mkdir();(out/"fetch_manifest.json").write_text("{}",encoding="utf8")
 row={"status":"ok","search":"Example","response":{"search":[{"id":"Q2","label":"Example","description":"province of Vietnam"}]}}
 (out/"search_responses.jsonl").write_text(json.dumps(row)+"\n",encoding="utf8")
 class FakeClient:
  def __init__(self,*a,**k):pass
  def get_json(self,*a,**k):return {"error":{"code":"invalidparammix"}}
 monkeypatch.setattr(mod,"ROOT",root);monkeypatch.setattr(mod,"WikidataClient",FakeClient)
 mod.fetch_history(out);record=jlines(out/"history_responses.jsonl")[0]
 assert record["status"]=="error" and "invalidparammix" in record["error"]
 with pytest.raises(FileExistsError):mod.fetch_history(out)

def test_real_run_registry_history_and_counts():
 root=Path(__file__).resolve().parents[1]/"data/week5/runs";out=root/"prompt03b_20261208"
 roles=jlines(out/"identity_final.jsonl");facts=jlines(out/"fact_history_final.jsonl");dates=jlines(out/"date_review.jsonl");summary=json.loads((out/"final_manifest.json").read_text(encoding="utf8"))
 assert len(roles)==75 and len({x["temp_id"] for x in roles})==75 and len(facts)==52 and len({x["fact_id"] for x in facts})==52
 assert all(x["verified_qid"] is None for x in roles)
 assert all(x["historical_status"]=="relation_mapping_unresolved" and x["label_status"]=="provisional" and x["official_provenance"] for x in facts)
 assert all(x["founding_date"] is None and x["object"] is None and x["object_type"]=="date" for x in dates)
 assert summary["role_status"]=={"qid_conflict":46,"qid_candidate":29} and summary["date_pending"]==23
 for row in roles:
  for revision in row["historical_revisions"]:
   if revision["status"]=="revision_retrieved":assert revision["timestamp"]<="2024-12-31T16:59:59Z"
 reg=load_temp_registry(root/"prompt03a_20261208/temp_registry.json"); before=json.dumps(reg,sort_keys=True)
 for key in reversed(list(reg)):assert allocate_temp_id(reg,key,"kept") == reg[key]["id"]
 assert json.dumps(reg,sort_keys=True)==before
