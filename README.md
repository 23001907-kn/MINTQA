# MINTQA Vietnamese dataset construction

This research project aims to build a new Vietnamese multi-hop question-answering dataset from Wikidata and verifiable Vietnamese sources, not translate an existing QA benchmark.

## Pilot v1 — tình trạng hiện tại

Bản công bố mã nguồn ban đầu không bao gồm dữ liệu pilot, bản lưu nguồn hay tài liệu có nội dung bên thứ ba đang chờ kiểm tra quyền tái phân phối. Các đường dẫn dữ liệu và báo cáo được nhắc dưới đây mô tả bản làm việc cục bộ; một số lệnh cần dữ liệu đó để chạy đầy đủ.

MINTQA nghiên cứu xây dựng dữ liệu hỏi đáp tiếng Việt theo chuỗi **Fact → Chain → QA**, với định danh, nguồn và bằng chứng để phục vụ kiểm tra. Pipeline hiện có schema, thu thập fact, tạo chain, QA draft và công cụ hỗ trợ review; chất lượng và bằng chứng vẫn cần người nghiên cứu kiểm tra.

Kho câu hỏi tổng hợp 24 QA duy nhất: **7 KEEP_DRAFT, 11 REVISE, 6 REJECT**. Các con số này bao gồm nhiều phiên bản và batch, không chỉ 5 QA của `data/pilot/`. Đây là dữ liệu nghiên cứu nháp; **chưa có dữ liệu gold**, chưa chứng minh đủ điều kiện phát hành benchmark. Xem `data/pilot/report.md` và `docs/pilot_review_report.md` về giới hạn của pilot.

### Cấu trúc chính

- `src/`: schema và các bước xử lý fact, chain, QA và review.
- `configs/`: cấu hình, quan hệ và chính sách nguồn.
- `tests/`: kiểm thử tự động; `scripts/`: các lệnh dựng và xuất dữ liệu.
- `data/pilot/`, `data/drafts/`, `data/expanded/`: dữ liệu pilot và các batch nháp.
- `docs/`: phương pháp, báo cáo chất lượng và hướng dẫn review.

### Cập nhật kho Excel

Chạy `python scripts/build_question_bank.py` từ thư mục dự án để tạo lại `data/MINTQA_QUESTION_BANK.xlsx` từ các batch hiện có. Script cần Python và Node với `@oai/artifact-tool` trong Codex runtime; có thể chỉ định thư mục runtime Node bằng biến `MINTQA_NODE_DEPS`. Script không chỉnh sửa dataset nguồn. Không có bảo đảm các đoạn trích hoặc bản lưu từ bên thứ ba được phép tái phân phối; phải kiểm tra điều kiện sử dụng từng nguồn trước khi công bố.

## Ghi chú lịch sử các giai đoạn

Các mục dưới đây mô tả trạng thái và số liệu tại từng giai đoạn; chúng không phải trạng thái hiện tại của toàn dự án.


The pipeline reads a small configured set of seed entities and permitted properties, loads statements and labels through `wbgetentities`, records raw API responses, filters them, and exports facts and measured statistics. The configured SPARQL endpoint is not yet used. No traversal beyond the seeds is performed; object entities are fetched only for labels. No cache or Wikipedia revision lookup is implemented.

## Installation and execution

Python 3.11+:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m src.collect_facts --config configs/config.yaml --limit 100 --dry-run
.\.venv\Scripts\python.exe -m src.collect_facts --config configs/config.yaml --limit 100
```

A real operator contact is mandatory in `configs/config.yaml`. Live collection requires network access. Existing facts or statistics cause the command to stop without overwriting; to perform a new run use a separate configuration and distinct output paths. `--dry-run` does not issue requests. Reproducibility here means preserving configuration and API responses for audit, not recreating a historical Wikidata snapshot. See `docs/methodology.md` for caveats.

## Layout and outputs

`configs/` stores configuration; `src/` contains code; `tests/` contains offline tests; `data/raw/` contains run-specific API response envelopes and rejection logs; `data/processed/` contains pilot artifacts. Planned outputs include `chains.jsonl`, `mintqa_vi.jsonl`, and `report.md` in their configured folders. `data/processed/facts.csv` uses UTF-8-SIG and JSON-encoded cells, including quoted strings and `null`; use `src.io_utils.read_csv` for typed round trips. JSONL uses UTF-8. Individual output files are renamed into place after writing, but publishing the CSV and statistics together is not a single transaction.

`KnowledgeFact` optional fields include object ID, source metadata, snapshot date, typed object and provenance metadata, article URL and revision, rank and domain. Empty qualifiers and references are permitted. A null object ID denotes a literal, not a Wikidata entity. In `FactChain`, answer_entity_id is optional; QA answer_id, knowledge_type and split, and validation reviewer and reviewed_at are optional. Collection leaves snapshot dates and article revision IDs unset when unknown.

## Pilot measured on 2026-11-19

The pilot examined 83 statements from six configured seeds and accepted 13 unique records: 7 entity-valued and 6 time-valued. Domains: literature 7, history 4, geography 2. Seventy were rejected for missing temporal qualifiers under the conservative pilot policy. Thirteen have Vietnamese Wikipedia links; zero have statement-level verified evidence. See `data/processed/collection_stats.json` and the corresponding raw run. These are pilot counts, not a dataset-quality claim.

## Phase 02B experimental run

`python -m src.phase02b --dry-run` prints bounded discovery queries. `python -m src.phase02b --limit 100 --per-node-limit 15` performs live SPARQL discovery followed by full Action API retrieval in a unique run directory. A manifest is written last; output files are not published as one atomic transaction. Original pilot files remain unchanged. SPARQL responses use a 24-hour request cache; Action API requests do not yet use the cache. The cache retains the response retrieval timestamp; a cache hit is not a new retrieval. The live run does not yet support cache clearing or fully offline replay through the CLI.

The latest experimental run accepted 27 of 310 inspected statements; 283 were excluded by the old temporal filter. These are unverified candidates, not a final dataset. Conflict triage and connectivity are preliminary. The separate relation classifier and alias normalization helper are not yet integrated into collection, and alias values and article revisions are not yet exported. Reference merging, time-aware graph checks, and domain expert review remain outstanding. The quality gate is not complete.

## Phase 02C status

The temporal classifier is connected to `parse_statement`; candidates with unknown temporal context are retained but are not eligible for QA. The 2026-11-19 Phase 02C run under `data/processed/runs/20261119T100153-03bc7f32/` contains 300 candidates, 20 focused review items, an offline audit of 283 old rejections, and preliminary graph statistics. No claim has statement-level verified evidence. The cache now applies to SPARQL and Action API calls; `--offline` requests cached responses only. Cache clearing, revision-aware invalidation, full provenance merging, temporal path compatibility and evidence review are not complete. Phase 02C needs revision before a quality-gate decision.

## Phase 03A

Unverified directed fact-chain candidates are generated from Phase 02C facts with `python -m src.generate_chains --run-only`. Their existence is not factual or temporal verification and all are QA-ineligible. See `docs/phase03a_report.md` for constraints, sampling bias, measured results and limitations. No QA questions have been generated.
