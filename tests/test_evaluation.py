import json
import subprocess
import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from warlpiri_synth.evaluation import compare_saved_runs


BASELINE_METADATA = {
    "run_id": "w-only-v1-test-001",
    "input_version": "v1",
    "input_hash": "input-hash",
    "lexicon_hash": "lexicon-hash",
    "grammar_cards_hash": "cards-hash",
}

WG_METADATA = {
    "run_id": "wg-v1-test-001",
    "input_version": "v1",
    "input_hash": "input-hash",
    "lexicon_hash": "lexicon-hash",
    "grammar_cards_hash": "cards-hash",
}

BASELINE_RECORDS = [
    {
        "input_id": f"enw-v1-00{number}",
        "output_text": f"baseline-{number}",
        "used_entry_ids": [f"lex-v1-{number}"],
        "unmapped_source_tokens": ["the"] if number <= 2 else [],
    }
    for number in range(1, 6)
]

WG_RECORDS = [
    {
        "input_id": f"enw-v1-00{number}",
        "output_text": f"wg-{number}",
        "candidate_entry_ids": [f"lex-v1-{number}"],
        "used_entry_ids": [f"lex-v1-{number}"],
        "selected_card_ids": ["g-v1-001"],
        "parse_status": "ok",
        "provider_error_type": None,
        "uncertainty": "working",
    }
    for number in range(1, 6)
]


def test_compare_saved_runs_selects_stable_structural_and_limitation_cases() -> None:
    """Removing stable sorting, trace checks, or unmapped-token evidence must fail this test."""
    summary, cases = compare_saved_runs(BASELINE_RECORDS, BASELINE_METADATA, WG_RECORDS, WG_METADATA)

    assert summary["input_alignment"] == {
        "baseline_count": 5,
        "wg_count": 5,
        "common_count": 5,
        "baseline_only_ids": [],
        "wg_only_ids": [],
        "exact_match": True,
    }
    assert summary["wg_structure"] == {
        "parse_status_counts": {"ok": 5},
        "records_with_nonempty_output": 5,
        "records_with_traceable_used_ids": 5,
        "records_with_selected_cards": 5,
        "provider_error_records": 0,
    }
    assert summary["case_material"] == {
        "wg_structured_trace": {"requested": 3, "selected": 3, "sufficient": True},
        "w_only_unmapped_limitation": {"requested": 2, "selected": 2, "sufficient": True},
    }
    assert [case["input_id"] for case in cases if case["category"] == "wg_structured_trace"] == [
        "enw-v1-001",
        "enw-v1-002",
        "enw-v1-003",
    ]
    assert [case["input_id"] for case in cases if case["category"] == "w_only_unmapped_limitation"] == [
        "enw-v1-001",
        "enw-v1-002",
    ]
    assert cases[0]["evidence"]["used_ids_subset_of_candidates"] is True
    assert cases[3]["evidence"]["unmapped_source_tokens"] == ["the"]


def test_compare_saved_runs_rejects_mismatched_resource_hashes() -> None:
    """Comparing runs built from different frozen resources must fail this test."""
    with pytest.raises(ValueError, match="lexicon_hash"):
        compare_saved_runs(
            BASELINE_RECORDS,
            BASELINE_METADATA,
            WG_RECORDS,
            {**WG_METADATA, "lexicon_hash": "different"},
        )


def test_compare_saved_runs_marks_missing_case_material_without_fabricating_cases() -> None:
    """Padding unavailable case categories with arbitrary rows must fail this test."""
    summary, cases = compare_saved_runs(
        BASELINE_RECORDS[:1],
        BASELINE_METADATA,
        WG_RECORDS[:1],
        WG_METADATA,
    )

    assert summary["case_material"] == {
        "wg_structured_trace": {"requested": 3, "selected": 1, "sufficient": False},
        "w_only_unmapped_limitation": {"requested": 2, "selected": 1, "sufficient": False},
    }
    assert len(cases) == 2


def _write_jsonl(path: Path, records: list[dict]) -> None:
    path.write_text("".join(json.dumps(record) + "\n" for record in records), encoding="utf-8")


def _write_run_dir(path: Path, filename: str, records: list[dict], metadata: dict) -> None:
    path.mkdir(parents=True)
    _write_jsonl(path / filename, records)
    (path / "run_metadata.json").write_text(json.dumps(metadata), encoding="utf-8")


def test_compare_runs_cli_writes_recomputable_artifacts(tmp_path: Path) -> None:
    """A CLI that calls a provider, overwrites output, or omits either artifact must fail this test."""
    baseline_dir = tmp_path / "baseline"
    wg_dir = tmp_path / "wg"
    output_dir = tmp_path / "comparison"
    _write_run_dir(baseline_dir, "baseline_outputs.jsonl", BASELINE_RECORDS, BASELINE_METADATA)
    _write_run_dir(wg_dir, "wg_outputs.jsonl", WG_RECORDS, WG_METADATA)
    config_path = tmp_path / "comparison.yaml"
    config_path.write_text(
        "\n".join(
            [
                'comparison_id: "comparison-v1-test-001"',
                f"baseline_run_dir: {json.dumps(baseline_dir.as_posix())}",
                f"wg_run_dir: {json.dumps(wg_dir.as_posix())}",
                f"output_dir: {json.dumps(output_dir.as_posix())}",
                "",
            ]
        ),
        encoding="utf-8",
    )
    compare_script = PROJECT_ROOT / "scripts" / "compare_runs.py"

    completed = subprocess.run(
        [sys.executable, str(compare_script), "--config", str(config_path)],
        cwd=PROJECT_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr
    summary = json.loads((output_dir / "comparison_summary.json").read_text(encoding="utf-8"))
    assert summary["comparison_id"] == "comparison-v1-test-001"
    assert summary["baseline_run_id"] == "w-only-v1-test-001"
    assert len((output_dir / "comparison_cases.jsonl").read_text(encoding="utf-8").splitlines()) == 5

    second = subprocess.run(
        [sys.executable, str(compare_script), "--config", str(config_path)],
        cwd=PROJECT_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )

    assert second.returncode == 1
    assert "refusing to replace existing comparison directory" in second.stderr
