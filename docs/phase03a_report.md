# Phase 03A: unverified fact-chain candidates

Source: Phase 02C run 20261119T100153-03bc7f32, 300 candidate facts, SHA256 6e48f07b1c3bd79df013039821225cfa5a0bd33984015b7dfaa298e33e2bb879. None has human approval. Domain labels are inherited sampling labels, not verified classifications. Fact IDs reference the immutable input for full qualifiers, references, statement IDs, aliases and evidence; these are not duplicated in each chain.

`FactGraph` builds directed labeled parallel edges keyed by QID; literal values have no graph expansion. Deterministic depth-first traversal yields one to four hops. Fact IDs and entity IDs must not repeat, literal values must terminate a chain, and all joins are directional. The identity is SHA256 over ordered fact IDs. A full structural count is subject to a 2,000,000 expansion safety bound; the emitted sample is separately limited to 500 per hop, 40 per property sequence and 1,000 edge expansions per start. Lexicographic traversal and these caps can bias selection and skip even one-hop candidates; the seed is reserved and does not drive random sampling. This is not stratified random sampling.

A direct start-to-end edge flags a structural shortcut; semantic equivalence is UNKNOWN, never automatically rejected. Temporal compatibility is UNKNOWN by default because no property sequence has an approved simultaneity rule. The optional interval helper compares full Gregorian day bounds only if explicit simultaneity is requested. It does not infer temporal compatibility for actual pilot chains. None are QA eligible or human verified. Conflict markers propagate from input facts; all fact review statuses are conservatively pending. Optional chain fields: answer_entity_id is null for literal answers, answer_literal is null for entity answers, source_run_id may be null for legacy records, and relation/evidence/review lists default empty for legacy Phase 01 records.

Pilot results: 226 entity nodes, 300 directed multigraph fact edges (294 entity and 6 literal). All structurally valid pre-sampling paths are 299, 1,890, 8,628, 9,860 for 1-4 hops. Emitted counts are 130, 293, 500, 500: total 1,423. Bounded traversal made 24,482 expansions; 5,000 attempted extensions repeated an entity. Limits skipped 9,791 pattern-capped and 8,268 hop-capped candidates; two start searches reached their expansion cap. The counts of skipped attempts are not necessarily unique chains. 121 emitted chains have structural shortcuts; eight contain conflicted facts. All 1,423 have temporal status UNKNOWN; zero are verified or QA eligible. There are 77 emitted property patterns; 1,235 chains use only P17/P131/P150/P36. Domain counts (nonexclusive) are geography 1,401, literature 97, history 12; 87 have multiple inherited labels. 36 distinct starts and 146 entity answers appear. The source is heavily geography-biased.

On Python 3.13.7 the initial traversal measured 4.484 seconds, 9,095,319 peak Python tracemalloc bytes and approximately 317 emitted chains/s; this is not process RSS and excludes the separately performed exhaustive count and verification. A subsequent run including full counting measured 4.273 seconds and 20,767,731 peak tracemalloc bytes; timings are single observations, not benchmarks. The regenerated chain JSONL matched the initial JSONL SHA256. Input facts and previous research outputs were not modified.

Reproduce into a new run directory without replacing public copies:

```
python -m src.generate_chains --run-only
python -m pytest -q
```

Primary outputs are `data/candidates/chain_candidates.jsonl`, `data/processed/chain_stats.json`, `data/processed/chain_rejections.json`; run-specific outputs and manifest are under `data/candidates/runs/`. The manifest is written last within a run; multi-file publication is not a single atomic transaction. Rejection entries include path-level cycle, sampling and shortcut reasons, while the expansion-limit count records stopped searches rather than each unexplored path.

Before Phase 03B, improve domain diversity, add expert-reviewed relation-aware temporal rules, review source statements and evidence, examine shortcut semantics, and assess selection bias. No generated chain is a verified fact, benchmark item, or ready-to-use QA example.
