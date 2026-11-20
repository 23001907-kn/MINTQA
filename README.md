# MINTQA Vietnamese dataset construction

This research project aims to build a new Vietnamese multi-hop question-answering dataset from Wikidata and verifiable Vietnamese sources, not translate an existing QA benchmark.

## Pilot v1 ? t?nh tr?ng hi?n t?i

B?n c?ng b? m? ngu?n ban ??u kh?ng bao g?m d? li?u pilot, b?n l?u ngu?n hay t?i li?u c? n?i dung b?n th? ba ?ang ch? ki?m tra quy?n t?i ph?n ph?i. C?c ???ng d?n d? li?u v? b?o c?o ???c nh?c d??i ??y m? t? b?n l?m vi?c c?c b?; m?t s? l?nh c?n d? li?u ?? ?? ch?y ??y ??.

MINTQA nghi?n c?u x?y d?ng d? li?u h?i ??p ti?ng Vi?t theo chu?i **Fact ? Chain ? QA**, v?i ??nh danh, ngu?n v? b?ng ch?ng ?? ph?c v? ki?m tra. Pipeline hi?n c? schema, thu th?p fact, t?o chain, QA draft v? c?ng c? h? tr? review; ch?t l??ng v? b?ng ch?ng v?n c?n ng??i nghi?n c?u ki?m tra.

Kho c?u h?i t?ng h?p 24 QA duy nh?t: **7 KEEP_DRAFT, 11 REVISE, 6 REJECT**. C?c con s? n?y bao g?m nhi?u phi?n b?n v? batch, kh?ng ch? 5 QA c?a `data/pilot/`. ??y l? d? li?u nghi?n c?u nh?p; **ch?a c? d? li?u gold**, ch?a ch?ng minh ?? ?i?u ki?n ph?t h?nh benchmark. Xem `data/pilot/report.md` v? `docs/pilot_review_report.md` v? gi?i h?n c?a pilot.

### C?u tr?c ch?nh

- `src/`: schema v? c?c b??c x? l? fact, chain, QA v? review.
- `configs/`: c?u h?nh, quan h? v? ch?nh s?ch ngu?n.
- `tests/`: ki?m th? t? ??ng; `scripts/`: c?c l?nh d?ng v? xu?t d? li?u.
- `data/pilot/`, `data/drafts/`, `data/expanded/`: d? li?u pilot v? c?c batch nh?p.
- `docs/`: ph??ng ph?p, b?o c?o ch?t l??ng v? h??ng d?n review.

### C?p nh?t kho Excel

Ch?y `python scripts/build_question_bank.py` t? th? m?c d? ?n ?? t?o l?i `data/MINTQA_QUESTION_BANK.xlsx` t? c?c batch hi?n c?. Script c?n Python v? Node v?i `@oai/artifact-tool` trong Codex runtime; c? th? ch? ??nh th? m?c runtime Node b?ng bi?n `MINTQA_NODE_DEPS`. Script kh?ng ch?nh s?a dataset ngu?n. Kh?ng c? b?o ??m c?c ?o?n tr?ch ho?c b?n l?u t? b?n th? ba ???c ph?p t?i ph?n ph?i; ph?i ki?m tra ?i?u ki?n s? d?ng t?ng ngu?n tr??c khi c?ng b?.

## Ghi ch? l?ch s? c?c giai ?o?n

C?c m?c d??i ??y m? t? tr?ng th?i v? s? li?u t?i t?ng giai ?o?n; ch?ng kh?ng ph?i tr?ng th?i hi?n t?i c?a to?n d? ?n.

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
