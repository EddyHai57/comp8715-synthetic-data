# W+G Structural Comparison Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Generate a reproducible, non-metric comparison from saved `v1` W-only and W+G outputs.

**Architecture:** `evaluation.py` loads only saved JSONL records and their run metadata, validates immutable input/resource identity and emits a deterministic summary plus case rows. `compare_runs.py` is thin CLI wiring around a versioned YAML config; it never imports provider code or generates text.

**Tech Stack:** Python standard library, existing `warlpiri_synth.io` JSONL/YAML/hash helpers, pytest.

## Global Constraints

- Inputs, lexicon and grammar-card hashes must match between the two saved runs.
- Evaluation must read saved outputs only and never perform provider calls.
- Output may report only record alignment, structural status, resource-ID traces, unmapped-token traces and explicit case evidence.
- Output must not make language-quality or benchmark-score claims.
- `comparison_cases.jsonl` must select at most three `wg_structured_trace` cases and at most two `w_only_unmapped_limitation` cases, in stable `input_id` order.
- If either requested case count is unavailable, the summary must state that plainly rather than fabricate a case.

---

### Task 1: Saved-run comparator

**Files:**

- Create: `src/warlpiri_synth/evaluation.py`
- Create: `tests/test_evaluation.py`

**Interfaces:**

- Consumes: W-only records with `input_id`, `output_text`, `used_entry_ids`, `unmapped_source_tokens`; W+G records with `input_id`, `output_text`, `candidate_entry_ids`, `used_entry_ids`, `selected_card_ids`, `parse_status`, `provider_error_type`; both `run_metadata.json` dictionaries.
- Produces: `compare_saved_runs(baseline_records, baseline_metadata, wg_records, wg_metadata) -> tuple[dict, list[dict]]`.

- [x] **Step 1: Write failing tests**

```python
def test_compare_saved_runs_selects_stable_structural_and_limitation_cases() -> None:
    summary, cases = compare_saved_runs(BASELINE_RECORDS, BASELINE_METADATA, WG_RECORDS, WG_METADATA)
    assert summary["input_alignment"] == {"baseline_count": 5, "wg_count": 5, "common_count": 5, "baseline_only_ids": [], "wg_only_ids": []}
    assert [case["input_id"] for case in cases if case["category"] == "wg_structured_trace"] == ["enw-v1-001", "enw-v1-002", "enw-v1-003"]
    assert [case["input_id"] for case in cases if case["category"] == "w_only_unmapped_limitation"] == ["enw-v1-001", "enw-v1-002"]

def test_compare_saved_runs_rejects_mismatched_resource_hashes() -> None:
    with pytest.raises(ValueError, match="lexicon_hash"):
        compare_saved_runs(BASELINE_RECORDS, BASELINE_METADATA, WG_RECORDS, {**WG_METADATA, "lexicon_hash": "different"})
```

- [x] **Step 2: Run the new tests and verify they fail**

Run: `python -m pytest tests/test_evaluation.py -q`

Expected: collection failure because `warlpiri_synth.evaluation` does not exist.

- [x] **Step 3: Implement the minimal comparator**

```python
def compare_saved_runs(baseline_records, baseline_metadata, wg_records, wg_metadata):
    _require_matching_metadata(baseline_metadata, wg_metadata)
    baseline_by_id = _index_unique(baseline_records, "baseline")
    wg_by_id = _index_unique(wg_records, "w+g")
    summary = _build_summary(baseline_by_id, wg_by_id, baseline_metadata, wg_metadata)
    cases = _build_cases(baseline_by_id, wg_by_id)
    return summary, cases
```

`_build_cases` must only select a W+G trace case when `parse_status == "ok"`, `output_text` is non-empty, every `used_entry_id` belongs to that record's `candidate_entry_ids`, and its ID is in both runs. A W-only limitation case must have a non-empty `unmapped_source_tokens` list. Both selectors sort by `input_id`; summary fields state requested versus selected counts.

- [x] **Step 4: Run comparator tests and verify they pass**

Run: `python -m pytest tests/test_evaluation.py -q`

Expected: all comparator tests pass.

### Task 2: Immutable comparison CLI and artifact layout

**Files:**

- Create: `configs/comparison_w_only_wg_v1.yaml`
- Create: `scripts/compare_runs.py`
- Modify: `tests/test_evaluation.py`
- Modify: `docs/data_contract.md`

**Interfaces:**

- Consumes: config keys `comparison_id`, `baseline_run_dir`, `wg_run_dir`, `output_dir`.
- Produces: `results/<comparison_id>/comparison_summary.json` and `comparison_cases.jsonl`.

- [x] **Step 1: Write a failing CLI test**

```python
def test_compare_runs_cli_writes_recomputable_artifacts(tmp_path: Path) -> None:
    completed = subprocess.run([sys.executable, str(COMPARE_SCRIPT), "--config", str(config_path)], capture_output=True, text=True)
    assert completed.returncode == 0, completed.stderr
    assert json.loads((output_dir / "comparison_summary.json").read_text())["comparison_id"] == "comparison-v1-test-001"
    assert len((output_dir / "comparison_cases.jsonl").read_text().splitlines()) == 5
```

- [x] **Step 2: Run the CLI test and verify it fails**

Run: `python -m pytest tests/test_evaluation.py::test_compare_runs_cli_writes_recomputable_artifacts -q`

Expected: failure because `scripts/compare_runs.py` does not exist.

- [x] **Step 3: Implement the thin CLI**

```python
config = load_simple_yaml(args.config)
output_dir = Path(config["output_dir"])
if output_dir.exists():
    raise FileExistsError(f"refusing to replace existing comparison directory: {output_dir}")
summary, cases = compare_saved_runs(
    read_jsonl(Path(config["baseline_run_dir"]) / "baseline_outputs.jsonl"),
    json.loads((Path(config["baseline_run_dir"]) / "run_metadata.json").read_text(encoding="utf-8")),
    read_jsonl(Path(config["wg_run_dir"]) / "wg_outputs.jsonl"),
    json.loads((Path(config["wg_run_dir"]) / "run_metadata.json").read_text(encoding="utf-8")),
)
```

Write `comparison_summary.json` with sorted keys and `comparison_cases.jsonl` through `write_jsonl`. Add the exact output file contract to `docs/data_contract.md`.

- [x] **Step 4: Run the focused tests and verify they pass**

Run: `python -m pytest tests/test_evaluation.py -q`

Expected: all comparator and CLI tests pass.

### Task 3: Run against the frozen experiment outputs

**Files:**

- Modify: `docs/experiment_log.md`
- Modify: `STATE.md`

- [x] **Step 1: Create the frozen comparison config**

```yaml
comparison_id: "comparison-w-only-vs-wg-v1-20260809-001"
baseline_run_dir: "results/w-only-v1-20260809-002"
wg_run_dir: "results/wg-v1-20260809-001"
output_dir: "results/comparison-w-only-vs-wg-v1-20260809-001"
```

- [x] **Step 2: Run the comparator after the full W+G run exists**

Run: `python scripts/compare_runs.py --config configs/comparison_w_only_wg_v1.yaml`

Expected: output directory contains both comparison files and summary reports identical input/resource hashes.

- [x] **Step 3: Re-run all tests and structural checks**

Run: `python -m pytest -q`

Run: `python scripts/check_input_coverage.py --lexicon resources/lexicon_v1.jsonl --cards resources/grammar_cards_v1.jsonl --inputs inputs/controlled_english_v1.jsonl`

Expected: test suite has no failures and input coverage reports `16/16 inputs covered`.

- [x] **Step 4: Record evidence and limitations**

Add a log row with paths and hashes, update `STATE.md` to Gate 5 only after the comparison summary proves frozen-input and resource-hash identity. If fewer than three trace cases or two W-only limitation cases are present, record the shortfall and do not describe the required case material as complete.
