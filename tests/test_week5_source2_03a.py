import json, shutil, sys
from pathlib import Path
from src.week5_pipeline import Fact
from scripts import week5_source2_03a as mod

def read(path):
 return [json.loads(s) for s in path.read_text(encoding="utf8").splitlines() if s]

def test_inventory_registry_and_rerun(tmp_path,monkeypatch):
 source=mod.ROOT
 paths=["data/week5/work/source2_mergers.csv","data/week5/work/source2_origin_candidates.csv","data/week5/source2/202_2025_QH15.pdf","data/week5/source2/202_2025_QH15.txt","data/week5/runs/prompt01_20261208_final/facts.jsonl","data/week5/runs/prompt02a4c_20261208/manifest_02a4c.json"]
 for name in paths:
  target=tmp_path/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source/name,target)
 monkeypatch.setattr(mod,"ROOT",tmp_path);monkeypatch.setattr(mod,"BASE",tmp_path/"data/week5")
 for name in ("one","two"):
  monkeypatch.setattr(sys,"argv",["test","--run-id",name]);mod.main()
 one=mod.BASE/"runs/one";two=mod.BASE/"runs/two"
 for name in ("province_inventory.jsonl","formation_facts.jsonl","temp_registry.json","date_decision_queue.jsonl","updated_review_queue.jsonl"):
  assert (one/name).read_bytes()==(two/name).read_bytes()
 inv=read(one/"province_inventory.jsonl"); facts=read(one/"formation_facts.jsonl");dates=read(one/"date_decision_queue.jsonl")
 assert len(inv)==34 and sum(x["type"]=="merged_new" for x in inv)==23 and sum(x["type"]=="unchanged" for x in inv)==11
 assert sum(x["old_count"] for x in inv)==52 and len(facts)==52 and len(dates)==23
 assert all(x["object"] is None and x["object_type"]=="date" for x in dates)
 assert all(x["resolution_passed_date"]=="2025-06-12" and x["government_operation_date"]=="2025-07-01" for x in dates)
 assert all(Fact.model_validate(x).label_status=="provisional" and x["t1_statement_status"]=="unknown" and x["effective_date"] is None for x in facts)
 same=[x for x in facts if x["fact_id"]=="S2-01-part-2"][0];assert same["subject_temp_id"]!=same["object_temp_id"]
 monkeypatch.setattr(sys,"argv",["test","--run-id","one"])
 import pytest
 with pytest.raises(FileExistsError):mod.main()


def test_updated_real_candidates_remain_provisional():
 path=Path(__file__).resolve().parents[1]/"data/week5/runs/prompt03a_20261208/updated_candidates.jsonl"
 facts=[Fact.model_validate(x) for x in read(path)]
 assert len(facts)==2
 assert all(x.label=="Updated" and x.old_value and x.object and x.old_value!=x.object for x in facts)
 assert all(x.label_status=="provisional" and x.check_result=="not_checked" and x.effective_date is None for x in facts)
 assert all(x.t1_evidence and x.t2_evidence and x.review_checks["intermediate_history_complete"] is False for x in facts)
