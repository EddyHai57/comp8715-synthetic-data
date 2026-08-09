# Three-Method v2 Report Materials Implementation Plan

> **For agentic workers:** Required workflow: implement each code task test-first and keep all generated comparison output in a new result directory. Do not commit this plan or any resulting work unless the user separately authorizes it.

**Goal:** Build a saved-only, reproducible comparison of W-only, W+G, and the LexC word baseline, then turn it into report-ready evidence material without making a language-quality claim.

**Architecture:** A small comparison module reads the frozen v2 input/resource files plus the three existing output directories. It rejects input/resource-hash mismatches, embeds the existing W+G validator result, preserves all 16 W+G rows including provider errors, and writes an immutable summary, all-record table, and bounded illustrative cases. Markdown report files consume only those artifacts and existing run metadata/protocol logs.

**Tech Stack:** Python standard library, existing `warlpiri_synth.io` and `warlpiri_synth.validation`, pytest, UTF-8 JSONL, Markdown.

## Global Constraints

- Read only saved v2 runs; do not issue provider requests or import credentials.
- Keep every v1/v2 run directory and the teammate checkout unchanged.
- Describe the TSV only as a **team-provided working lexicon** with unconfirmed licence status.
- Treat W-only versus W+G as the primary ablation; LexC is a secondary dictionary-style baseline.
- Retain all 16 W+G rows and explicitly preserve the two `provider_error` rows.
- Report structural/resource-trace evidence only; never report BLEU, chrF, translation accuracy, complete-MTOB figures, or a quality winner.
- The course Grade Case does not review external links; its final document must embed any evidence it uses.

## File Structure

- Create `src/warlpiri_synth/three_method_comparison.py`: saved-run validation, per-input three-arm records, summary counts, and bounded cases.
- Create `scripts/build_three_method_comparison.py`: immutable CLI that reads a YAML config and writes three comparison artifacts.
- Create `tests/test_three_method_comparison.py`: isolated fixtures for alignment, error preservation, resource mismatch rejection, and immutable CLI output.
- Create `configs/three_method_comparison_v2_team_20260810_001.yaml`: paths for the frozen bundle and three saved v2 runs.
- Create `results/three-method-comparison-v2-team-20260810-001/`: generated `three_method_summary.json`, `three_method_records.jsonl`, and `three_method_cases.jsonl`.
- Create `report/v2_three_method_comparison_materials.md`: report tables, cases, claim/evidence/limitation matrix, and a Grade Case embedding note.
- Create `report/v2_three_method_report_ready_draft.md`: a structured prose draft with the required scope, methods, results, interpretation, limitations, and reproducibility appendix.

### Task 1: Define the saved-only three-method contract

**Files:**

- Create: `tests/test_three_method_comparison.py`
- Create: `src/warlpiri_synth/three_method_comparison.py`

**Consumes:** Three run metadata objects, three JSONL record lists, frozen input records, normalized lexicon records, and grammar-card records.

**Produces:** `compare_three_saved_runs(...) -> (summary, records, cases)`.

- [ ] Write fixtures with two frozen inputs, matching v2 metadata for all arms, one `ok` W+G row, and one valid `provider_error` W+G row.
- [ ] Assert exact three-way input/resource alignment, `grammar_cards_actually_used` as false/true/false for W-only/W+G/LexC, per-arm unmapped counts, LexC seed/fallback metadata, both W+G status counts, and the validator summary.
- [ ] Assert that changing only LexC's lexicon hash raises a `ValueError` naming `lexicon_hash`.
- [ ] Run `python -m pytest -q tests/test_three_method_comparison.py`; expect import failure because the module does not yet exist.
- [ ] Implement the smallest pure comparison module: unique ID indexing, required metadata matching, W+G validation through `validate_wg_records`, per-input records, aggregate structural counts, and four cases (two representative trace rows plus every provider-error row).
- [ ] Re-run the focused test and expect all assertions to pass.

### Task 2: Add immutable CLI materialization

**Files:**

- Create: `scripts/build_three_method_comparison.py`
- Modify: `tests/test_three_method_comparison.py`
- Create: `configs/three_method_comparison_v2_team_20260810_001.yaml`

**Consumes:** Restricted project YAML, saved directories and the Task 1 comparison API.

**Produces:** A new directory containing one sorted JSON summary and two JSONL files; an existing output directory is rejected.

- [ ] Add a CLI fixture that writes temporary input/resource/run files and a temporary config.
- [ ] Assert the CLI writes all three artifacts, includes its config SHA-256, and rejects a second run to the same output directory.
- [ ] Run the focused CLI test and expect failure because the script is absent.
- [ ] Implement the CLI with `load_simple_yaml`, `read_jsonl`, `sha256_file`, and `write_jsonl`; it must never import provider code or write to source-run directories.
- [ ] Create the real config pointing only at the frozen v2 bundle and the three saved project-owned run directories.
- [ ] Re-run the focused test and expect all assertions to pass.

### Task 3: Materialize and verify the actual v2 comparison

**Files:**

- Create: `results/three-method-comparison-v2-team-20260810-001/three_method_summary.json`
- Create: `results/three-method-comparison-v2-team-20260810-001/three_method_records.jsonl`
- Create: `results/three-method-comparison-v2-team-20260810-001/three_method_cases.jsonl`

**Consumes:** The Task 2 real config and only immutable prior artifacts.

- [ ] Run `python scripts/build_three_method_comparison.py --config configs/three_method_comparison_v2_team_20260810_001.yaml`.
- [ ] Run `python scripts/validate_wg_run.py` against the frozen v2 W+G output and compare its validator summary with the generated three-method summary.
- [ ] Check that all 16 IDs occur exactly once in the new all-record table, W+G has 14 `ok` and two `provider_error` rows, and all three metadata hashes equal the frozen bundle hashes.
- [ ] Record output SHA-256 values in the report material rather than altering prior results.

### Task 4: Write report-ready evidence and prose

**Files:**

- Create: `report/v2_three_method_comparison_materials.md`
- Create: `report/v2_three_method_report_ready_draft.md`

**Consumes:** Task 3 material, original run metadata, the existing comparison summary/cases, resource inventory, protocol, issue log, and Sprint Grade Case rubric/template.

**Produces:** Self-contained Markdown tables and prose ready to copy into a Grade Case's Execution and Quality section or appendix.

- [ ] Include a method/resource table stating the primary and secondary comparison roles, vocabulary selection behaviour, actual grammar-card use, trace fields, and provider-error handling.
- [ ] Include a claim/evidence/limitation matrix with local artifact paths, not external links.
- [ ] Include three same-input examples and a separate two-row provider-error table; describe trace differences only and state that they do not adjudicate linguistic correctness.
- [ ] Include the missing historical JSONL, unconfirmed licence, unverified working grammar cards, 16-input scope, dirty-run metadata, and non-quality-evaluation limitations.
- [ ] Include a Grade Case embedding note that does not invent team grade bands, stakeholder evidence, or feedback.

### Task 5: Final report audit

**Files:**

- Verify: all Task 1–4 files only.

- [ ] Run `python -m pytest -q`.
- [ ] Run the W+G validator and inspect the generated summary/cases with a read-only JSON checker.
- [ ] Search report files for banned quality metrics, official-dictionary claims, external URLs, and unsupported “better” wording.
- [ ] Run `git diff --check`, inspect the scoped diff, and confirm the teammate checkout remains clean.
- [ ] Do not stage, commit, push, open a PR, merge, or publish the dictionary.
