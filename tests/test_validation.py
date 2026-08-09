import json
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from warlpiri_synth.validation import validate_wg_records


INPUTS = [
    {"input_id": "enw-v1-001"},
    {"input_id": "enw-v1-002"},
]
LEXICON = [
    {"entry_id": "lex-v1-001"},
    {"entry_id": "lex-v1-002"},
]
CARDS = [{"card_id": "g-v1-001"}]
VALID_RECORDS = [
    {
        "input_id": "enw-v1-001",
        "output_text": "output-one",
        "candidate_entry_ids": ["lex-v1-001"],
        "used_entry_ids": ["lex-v1-001"],
        "selected_card_ids": ["g-v1-001"],
        "parse_status": "ok",
    },
    {
        "input_id": "enw-v1-002",
        "output_text": "output-two",
        "candidate_entry_ids": ["lex-v1-002"],
        "used_entry_ids": ["lex-v1-002"],
        "selected_card_ids": ["g-v1-001"],
        "parse_status": "ok",
    },
]


def test_validate_wg_records_accepts_exact_inputs_and_traceable_resources() -> None:
    """Dropping an exact-input, known-resource or used-ID-subset check must fail this test."""
    summary = validate_wg_records(VALID_RECORDS, INPUTS, LEXICON, CARDS)

    assert summary == {
        "valid": True,
        "record_count": 2,
        "distinct_input_ids": 2,
        "parse_status_counts": {"ok": 2},
        "missing_input_ids": [],
        "unexpected_input_ids": [],
        "duplicate_input_ids": [],
        "unknown_candidate_entry_ids": [],
        "unknown_selected_card_ids": [],
        "used_entry_ids_outside_candidates": [],
        "provider_error_preservation_violations": [],
        "forbidden_field_hits": [],
    }


def test_validate_wg_records_reports_concrete_structural_violations() -> None:
    """Accepting unknown IDs, leaked request fields or populated provider-error output must fail this test."""
    invalid_record = {
        "input_id": "enw-v1-001",
        "output_text": "must be empty for provider errors",
        "candidate_entry_ids": ["lex-v1-unknown"],
        "used_entry_ids": ["lex-v1-001"],
        "selected_card_ids": ["g-v1-unknown"],
        "parse_status": "provider_error",
        "english_input": "must not be persisted in output",
    }

    summary = validate_wg_records([invalid_record], INPUTS[:1], LEXICON, CARDS)

    assert summary["valid"] is False
    assert summary["unknown_candidate_entry_ids"] == ["enw-v1-001:lex-v1-unknown"]
    assert summary["unknown_selected_card_ids"] == ["enw-v1-001:g-v1-unknown"]
    assert summary["used_entry_ids_outside_candidates"] == ["enw-v1-001:lex-v1-001"]
    assert summary["provider_error_preservation_violations"] == ["enw-v1-001"]
    assert summary["forbidden_field_hits"] == ["enw-v1-001:english_input"]


def _write_jsonl(path: Path, records: list[dict]) -> None:
    path.write_text("".join(json.dumps(record) + "\n" for record in records), encoding="utf-8")


def test_validate_wg_run_cli_returns_a_read_only_json_summary(tmp_path: Path) -> None:
    """A validator that writes run outputs, calls a provider or hides invalid status must fail this test."""
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    _write_jsonl(run_dir / "wg_outputs.jsonl", VALID_RECORDS[:1])
    inputs_path = tmp_path / "inputs.jsonl"
    lexicon_path = tmp_path / "lexicon.jsonl"
    cards_path = tmp_path / "cards.jsonl"
    _write_jsonl(inputs_path, INPUTS[:1])
    _write_jsonl(lexicon_path, LEXICON)
    _write_jsonl(cards_path, CARDS)
    script = PROJECT_ROOT / "scripts" / "validate_wg_run.py"

    completed = subprocess.run(
        [
            sys.executable,
            str(script),
            "--run-dir",
            str(run_dir),
            "--inputs",
            str(inputs_path),
            "--lexicon",
            str(lexicon_path),
            "--cards",
            str(cards_path),
        ],
        cwd=PROJECT_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr
    assert json.loads(completed.stdout) == {
        "distinct_input_ids": 1,
        "duplicate_input_ids": [],
        "forbidden_field_hits": [],
        "missing_input_ids": [],
        "parse_status_counts": {"ok": 1},
        "provider_error_preservation_violations": [],
        "record_count": 1,
        "unexpected_input_ids": [],
        "unknown_candidate_entry_ids": [],
        "unknown_selected_card_ids": [],
        "used_entry_ids_outside_candidates": [],
        "valid": True,
    }
