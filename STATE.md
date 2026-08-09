# Project State

## Current phase

**Phase H — three-method report materials complete; awaiting submission, commit, or publication decision** on branch `chore/bootstrap`.

## Confirmed workspace

- Canonical remote: `git@github.com:EddyHai57/comp8715-synthetic-data.git`
- Canonical branch: `main`
- Local canonical checkout: `D:\ANU\8715\synthetic-data-methodologies\comp8715-synthetic-data`
- Legacy reference checkout: `..\references\lexc-draft-plan` on `lexc-minimal`
- MTOB reference checkout: not yet cloned; HTTPS access timed out in the current network environment

## Decisions already made

1. This is a long-lived public group repository, not a continuation of the legacy demo repository.
2. The first experimental scope is English-to-Warlpiri `W-only` versus `W+G`.
3. MTOB debug is a parallel method-understanding track; it does not block the Warlpiri prototype.
4. Two active contributors will work in separate feature branches after bootstrap merges.
5. One explicitly approved DeepSeek provider smoke has completed; no commit,
   push, pull request or Notion update has been authorized.

## Bootstrap status

- [x] Canonical repository created and cloned
- [x] Legacy `lexc-minimal` reference cloned
- [x] Local project directory layout created
- [x] Documentation and architecture skeleton created locally
- [x] Bootstrap commit `8e6c550` pushed to `origin/chore/bootstrap`
- [x] Gate 0 bootstrap audit accepted
- [x] Normalized `v1` lexicon and grammar-card working resources created
- [x] Gate 1 resource contract accepted
- [x] Frozen 16 controlled English `v1` inputs with lexical coverage
- [x] Gate 2 input freeze accepted
- [x] Saved auditable W-only run `w-only-v1-20260809-002`
- [x] Gate 3 W-only baseline accepted
- [x] Saved W+G dry-run `wg-v1-20260809-001-dry-run`
- [x] Gate 4 one-input provider smoke `wg-smoke-v1-20260809-001` saved and structurally checked
- [x] Offline comparison evaluator and immutable comparison config prepared
- [x] Full W+G run `wg-v1-20260809-001` saved with 16 structurally valid records
- [x] Gate 5 comparison `comparison-w-only-vs-wg-v1-20260809-001` saved with exact input/resource alignment and required case material

## Immediate next step

Gate 5 is the stopping point. Do not begin report writing, commit, push, pull
request, merge or any further provider run unless the user explicitly chooses
the next phase.

## V2 team-provided lexicon intake

**Gates 0–5 complete; awaiting user report-stage decision.** The prior `v1`
resources and saved runs remain immutable and unchanged.

- The legacy LexC configuration still points to the missing
  `scraper/output/warlpiri_lexicon.jsonl` resource.
- `references/lexc-draft-plan/LexC-Gen/lexicons/en_wbp.tsv` is an available
  1,557-row, headerless English-to-Warlpiri TSV candidate, but it is not
  evidenced as the exact historical JSONL run resource.
- The local LexC materials provide no licence file or resource-level licence.
  Their documentation links the intended scrape to AusIL and records
  AusIL/ICIP material as private-use-only pending permission. It must therefore
  be described only as a **team-provided working lexicon** unless stronger
  source and licensing evidence is supplied.
- At Gate 0, no candidate data had been copied or adapted and no provider/API
  call had been made; later local-only v2 artifacts are recorded below.

## V2 controlled local runs

- A local v2 snapshot and normalized JSONL now exist under
  `resources/v2_team_lexicon/`; their source remains licence-unconfirmed and
  the resource remains a team-provided working lexicon only.
- `inputs/v2_team_lexicon/controlled_english_v2_team.jsonl` retains the 16
  frozen v1 English sentences and card assignments while binding exact TSV
  glosses for v2 retrieval. Its coverage check passed 16/16.
- Saved local W-only and LexC word-baseline runs use the same v2 input,
  normalized lexicon and grammar-card hashes. The LexC run writes only under
  this repository's `results/` directory.
- The 16-input W+G dry-run remains preserved separately with provider
  `not-called`. After explicit DeepSeek and process-local credential approval,
  `wg-v2-team-20260810-001` saved a full output using the same v2 bundle.
  Validation reports 16 aligned records: 14 `ok` outputs and two preserved
  `provider_error` records; no credential was displayed, stored, or committed.
- `comparison-w-only-vs-wg-v2-team-20260810-001` has exact equality of the
  v2 input, lexicon and grammar-card hashes across 16 input IDs. It is a
  structural/resource-trace comparison only. LexC remains an additional
  dictionary-style baseline, not a quality-comparison arm. The team-provided
  working lexicon licence remains unconfirmed (I-005).
- `three-method-comparison-v2-team-20260810-001` is a new saved-only report
  material. It verifies 16-way input/resource alignment across W-only, W+G
  and LexC; it preserves all 16 W+G records, including two `provider_error`
  rows. Its use is limited to method, trace and failure-accounting evidence.
- `report/v2_three_method_comparison_materials.md` and
  `report/v2_three_method_report_ready_draft.md` now provide report-ready
  tables, bounded cases, limitations and a Sprint Grade Case embedding note.
  They include no external URL, dictionary dump or language-quality conclusion.
