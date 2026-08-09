import json
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHECK_SCRIPT = PROJECT_ROOT / "scripts" / "check_input_coverage.py"


def _write_jsonl(path: Path, records: list[dict]) -> None:
    path.write_text("".join(json.dumps(record) + "\n" for record in records), encoding="utf-8")


def _write_valid_fixture(tmp_path: Path) -> tuple[Path, Path, Path]:
    lexicon_path = tmp_path / "lexicon.jsonl"
    cards_path = tmp_path / "cards.jsonl"
    inputs_path = tmp_path / "inputs.jsonl"
    _write_jsonl(
        lexicon_path,
        [
            {"entry_id": "lex-v1-n001", "english_glosses": ["dog"]},
            {"entry_id": "lex-v1-v001", "english_glosses": ["ran"]},
        ],
    )
    _write_jsonl(cards_path, [{"card_id": "g-v1-005", "status": "working"}])
    _write_jsonl(
        inputs_path,
        [
            {
                "input_id": f"enw-v1-{index:03d}",
                "english_input": "The dog ran.",
                "required_glosses": ["dog", "ran"],
                "candidate_card_ids": ["g-v1-005"],
                "input_version": "v1",
                "status": "frozen",
            }
            for index in range(1, 11)
        ],
    )
    return lexicon_path, cards_path, inputs_path


def _run_check(lexicon_path: Path, cards_path: Path, inputs_path: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            sys.executable,
            str(CHECK_SCRIPT),
            "--lexicon",
            str(lexicon_path),
            "--cards",
            str(cards_path),
            "--inputs",
            str(inputs_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )


def test_check_input_coverage_accepts_frozen_covered_set(tmp_path: Path) -> None:
    """Removing coverage, a working card, or a frozen-field invariant must fail this test."""
    lexicon_path, cards_path, inputs_path = _write_valid_fixture(tmp_path)

    completed = _run_check(lexicon_path, cards_path, inputs_path)

    assert completed.returncode == 0, completed.stderr
    assert "10/10 inputs covered" in completed.stdout


def test_check_input_coverage_rejects_missing_gloss(tmp_path: Path) -> None:
    """A required gloss absent from the lexical resource must make the checker fail."""
    lexicon_path, cards_path, inputs_path = _write_valid_fixture(tmp_path)
    records = [json.loads(line) for line in inputs_path.read_text(encoding="utf-8").splitlines()]
    records[4]["required_glosses"] = ["missing"]
    _write_jsonl(inputs_path, records)

    completed = _run_check(lexicon_path, cards_path, inputs_path)

    assert completed.returncode == 1
    assert "enw-v1-005: missing glosses: missing" in completed.stdout


def test_check_input_coverage_accepts_a_versioned_v2_binding(tmp_path: Path) -> None:
    """A v2 input must be checked against its declared version, not forced to v1."""
    lexicon_path, cards_path, inputs_path = _write_valid_fixture(tmp_path)
    records = [json.loads(line) for line in inputs_path.read_text(encoding="utf-8").splitlines()]
    for record in records:
        record["input_version"] = "v2-team"
    _write_jsonl(inputs_path, records)

    from scripts.check_input_coverage import check_input_coverage

    assert check_input_coverage(lexicon_path, cards_path, inputs_path, expected_input_version="v2-team") == []
