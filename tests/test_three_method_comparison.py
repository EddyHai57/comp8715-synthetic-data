import json
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from warlpiri_synth.three_method_comparison import compare_three_saved_runs


COMMON_METADATA = {
    "input_version": "v2-team",
    "input_hash": "input-hash",
    "lexicon_hash": "lexicon-hash",
    "grammar_cards_hash": "cards-hash",
}

W_ONLY_METADATA = {
    **COMMON_METADATA,
    "run_id": "w-only-v2-team-test-001",
    "pipeline": "w-only",
    "provider": "none",
    "model": "none",
}

LEXC_METADATA = {
    **COMMON_METADATA,
    "run_id": "lexc-word-v2-team-test-001",
    "pipeline": "lexc-word-baseline",
    "provider": "none",
    "model": "LexC-Gen TSV word translator",
    "source_snapshot_hash": "tsv-snapshot-hash",
    "translate_seed": 0,
    "unknown_fallback": "passthrough",
}

WG_METADATA = {
    **COMMON_METADATA,
    "run_id": "wg-v2-team-test-001",
    "pipeline": "w+g",
    "provider": "deepseek",
    "model": "deepseek-v4-flash",
    "temperature": 0.0,
}

INPUTS = [
    {
        "input_id": "enw-v1-001",
        "english_input": "The dog ran.",
        "input_version": "v2-team",
    },
    {
        "input_id": "enw-v1-002",
        "english_input": "The child dug.",
        "input_version": "v2-team",
    },
]

LEXICON = [{"entry_id": "lex-v2-team-000001"}, {"entry_id": "lex-v2-team-000002"}]
CARDS = [{"card_id": "g-v1-001"}]

W_ONLY_RECORDS = [
    {
        "run_id": W_ONLY_METADATA["run_id"],
        "input_id": "enw-v1-001",
        "input_version": "v2-team",
        "output_text": "the maliki ran",
        "used_entry_ids": ["lex-v2-team-000001"],
        "unmapped_source_tokens": ["the", "ran"],
    },
    {
        "run_id": W_ONLY_METADATA["run_id"],
        "input_id": "enw-v1-002",
        "input_version": "v2-team",
        "output_text": "the wita dug",
        "used_entry_ids": ["lex-v2-team-000002"],
        "unmapped_source_tokens": ["the", "dug"],
    },
]

LEXC_RECORDS = [
    {
        "run_id": LEXC_METADATA["run_id"],
        "input_id": "enw-v1-001",
        "input_version": "v2-team",
        "output_text": "the maliki ran",
        "used_entry_ids": ["lex-v2-team-000001"],
        "unmapped_source_tokens": ["the", "ran"],
        "translated_token_count": 1,
    },
    {
        "run_id": LEXC_METADATA["run_id"],
        "input_id": "enw-v1-002",
        "input_version": "v2-team",
        "output_text": "the wita dug",
        "used_entry_ids": ["lex-v2-team-000002"],
        "unmapped_source_tokens": ["the", "dug"],
        "translated_token_count": 1,
    },
]

WG_RECORDS = [
    {
        "run_id": WG_METADATA["run_id"],
        "input_id": "enw-v1-001",
        "input_version": "v2-team",
        "output_text": "maliki parnkaja",
        "candidate_entry_ids": ["lex-v2-team-000001"],
        "used_entry_ids": ["lex-v2-team-000001"],
        "selected_card_ids": ["g-v1-001"],
        "parse_status": "ok",
        "provider_error_type": None,
        "uncertainty": "working",
    },
    {
        "run_id": WG_METADATA["run_id"],
        "input_id": "enw-v1-002",
        "input_version": "v2-team",
        "output_text": "",
        "candidate_entry_ids": ["lex-v2-team-000002"],
        "used_entry_ids": [],
        "selected_card_ids": ["g-v1-001"],
        "parse_status": "provider_error",
        "provider_error_type": "transport_error",
        "uncertainty": "provider error preserved",
    },
]


def _comparison_inputs() -> tuple:
    return (
        W_ONLY_RECORDS,
        W_ONLY_METADATA,
        LEXC_RECORDS,
        LEXC_METADATA,
        WG_RECORDS,
        WG_METADATA,
        INPUTS,
        LEXICON,
        CARDS,
    )


def test_compare_three_saved_runs_preserves_all_arms_and_provider_errors() -> None:
    """Dropping LexC controls, W+G errors, validator evidence, or card-use flags must fail."""
    summary, records, cases = compare_three_saved_runs(*_comparison_inputs())

    assert summary["input_alignment"] == {
        "expected_count": 2,
        "w_only_count": 2,
        "lexc_word_count": 2,
        "wg_count": 2,
        "w_only_only_ids": [],
        "lexc_word_only_ids": [],
        "wg_only_ids": [],
        "all_exact_match": True,
    }
    assert summary["resource_alignment"] == {
        "input_version": "v2-team",
        "input_hash": "input-hash",
        "lexicon_hash": "lexicon-hash",
        "grammar_cards_hash": "cards-hash",
        "lexc_source_snapshot_hash": "tsv-snapshot-hash",
    }
    assert summary["methods"]["w_only"]["actual_grammar_card_use"] is False
    assert summary["methods"]["wg"]["actual_grammar_card_use"] is True
    assert summary["methods"]["lexc_word"]["actual_grammar_card_use"] is False
    assert summary["methods"]["lexc_word"]["translate_seed"] == 0
    assert summary["methods"]["lexc_word"]["unknown_fallback"] == "passthrough"
    assert summary["methods"]["w_only"]["unmapped_source_token_count"] == 4
    assert summary["methods"]["lexc_word"]["translated_token_count"] == 2
    assert summary["methods"]["wg"]["parse_status_counts"] == {
        "ok": 1,
        "provider_error": 1,
    }
    assert summary["wg_validator_summary"]["valid"] is True
    assert summary["wg_validator_summary"]["provider_error_preservation_violations"] == []
    assert [record["input_id"] for record in records] == ["enw-v1-001", "enw-v1-002"]
    assert records[1]["wg"]["parse_status"] == "provider_error"
    assert records[1]["wg"]["provider_error_type"] == "transport_error"
    assert [case["category"] for case in cases] == [
        "three_method_trace",
        "wg_provider_error",
    ]


def test_compare_three_saved_runs_rejects_lexc_resource_mismatch() -> None:
    """Allowing LexC to use a different normalized lexicon would invalidate the control."""
    args = list(_comparison_inputs())
    args[3] = {**LEXC_METADATA, "lexicon_hash": "different-lexicon"}

    with pytest.raises(ValueError, match="lexicon_hash"):
        compare_three_saved_runs(*args)


def _write_jsonl(path: Path, records: list[dict]) -> None:
    path.write_text("".join(json.dumps(record) + "\n" for record in records), encoding="utf-8")


def _write_run(path: Path, filename: str, records: list[dict], metadata: dict) -> None:
    path.mkdir(parents=True)
    _write_jsonl(path / filename, records)
    (path / "run_metadata.json").write_text(json.dumps(metadata), encoding="utf-8")


def test_three_method_cli_writes_immutable_saved_only_artifacts(tmp_path: Path) -> None:
    """A CLI that overwrites output or omits all-record/error material must fail this test."""
    input_path = tmp_path / "inputs.jsonl"
    lexicon_path = tmp_path / "lexicon.jsonl"
    cards_path = tmp_path / "cards.jsonl"
    _write_jsonl(input_path, INPUTS)
    _write_jsonl(lexicon_path, LEXICON)
    _write_jsonl(cards_path, CARDS)
    frozen_hashes = {
        "input_hash": sha256(input_path.read_bytes()).hexdigest(),
        "lexicon_hash": sha256(lexicon_path.read_bytes()).hexdigest(),
        "grammar_cards_hash": sha256(cards_path.read_bytes()).hexdigest(),
    }
    w_only_metadata = {**W_ONLY_METADATA, **frozen_hashes}
    lexc_metadata = {**LEXC_METADATA, **frozen_hashes}
    wg_metadata = {**WG_METADATA, **frozen_hashes}
    w_only_dir = tmp_path / "w-only"
    lexc_dir = tmp_path / "lexc"
    wg_dir = tmp_path / "wg"
    output_dir = tmp_path / "three-method-comparison"
    _write_run(w_only_dir, "baseline_outputs.jsonl", W_ONLY_RECORDS, w_only_metadata)
    _write_run(lexc_dir, "lexc_outputs.jsonl", LEXC_RECORDS, lexc_metadata)
    _write_run(wg_dir, "wg_outputs.jsonl", WG_RECORDS, wg_metadata)
    config_path = tmp_path / "three_method.yaml"
    config_path.write_text(
        "\n".join(
            [
                'comparison_id: "three-method-test-001"',
                f"input_path: {json.dumps(input_path.as_posix())}",
                f"lexicon_path: {json.dumps(lexicon_path.as_posix())}",
                f"grammar_cards_path: {json.dumps(cards_path.as_posix())}",
                f"w_only_run_dir: {json.dumps(w_only_dir.as_posix())}",
                f"lexc_word_run_dir: {json.dumps(lexc_dir.as_posix())}",
                f"wg_run_dir: {json.dumps(wg_dir.as_posix())}",
                f"output_dir: {json.dumps(output_dir.as_posix())}",
                "",
            ]
        ),
        encoding="utf-8",
    )
    script = PROJECT_ROOT / "scripts" / "build_three_method_comparison.py"

    completed = subprocess.run(
        [sys.executable, str(script), "--config", str(config_path)],
        cwd=PROJECT_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr
    summary = json.loads((output_dir / "three_method_summary.json").read_text(encoding="utf-8"))
    records = (output_dir / "three_method_records.jsonl").read_text(encoding="utf-8").splitlines()
    cases = (output_dir / "three_method_cases.jsonl").read_text(encoding="utf-8").splitlines()
    assert summary["comparison_id"] == "three-method-test-001"
    assert summary["comparison_config_hash"]
    assert summary["wg_validator_summary"]["valid"] is True
    assert len(records) == 2
    assert len(cases) == 2

    second = subprocess.run(
        [sys.executable, str(script), "--config", str(config_path)],
        cwd=PROJECT_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )

    assert second.returncode == 1
    assert "refusing to replace existing comparison directory" in second.stderr
