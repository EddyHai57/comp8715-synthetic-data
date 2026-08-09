import hashlib
import json
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BUILD_SCRIPT = PROJECT_ROOT / "scripts" / "build_v2_input_binding.py"


def _write_jsonl(path: Path, records: list[dict]) -> None:
    path.write_text("".join(json.dumps(record) + "\n" for record in records), encoding="utf-8")


def test_v2_binding_keeps_frozen_sentences_and_selects_exact_team_glosses(tmp_path: Path) -> None:
    """Changing sentence text or inventing a non-TSV gloss must fail this test."""
    source_inputs = tmp_path / "controlled_english_v1.jsonl"
    source_records = [
        {
            "input_id": "enw-v1-001",
            "english_input": "The man ran.",
            "required_glosses": ["man", "ran"],
            "candidate_card_ids": ["g-v1-001"],
            "input_version": "v1",
            "status": "frozen",
        },
        {
            "input_id": "enw-v1-002",
            "english_input": "The Aboriginal person did run.",
            "required_glosses": ["Aboriginal person", "ran"],
            "candidate_card_ids": ["g-v1-002"],
            "input_version": "v1",
            "status": "frozen",
        },
    ]
    _write_jsonl(source_inputs, source_records)
    lexicon = tmp_path / "lexicon_v2_team.jsonl"
    _write_jsonl(
        lexicon,
        [
            {"entry_id": "lex-v2-team-000001", "english_glosses": ["man"]},
            {"entry_id": "lex-v2-team-000002", "english_glosses": ["person"]},
            {"entry_id": "lex-v2-team-000003", "english_glosses": ["run"]},
        ],
    )
    cards = tmp_path / "grammar_cards_v1.jsonl"
    _write_jsonl(cards, [{"card_id": "g-v1-001", "status": "working"}])
    output_dir = tmp_path / "inputs"

    completed = subprocess.run(
        [
            sys.executable,
            str(BUILD_SCRIPT),
            "--source-inputs",
            str(source_inputs),
            "--lexicon",
            str(lexicon),
            "--grammar-cards",
            str(cards),
            "--output-dir",
            str(output_dir),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr
    bound_path = output_dir / "controlled_english_v2_team.jsonl"
    bound_records = [json.loads(line) for line in bound_path.read_text(encoding="utf-8").splitlines()]
    assert bound_records == [
        {
            **source_records[0],
            "input_version": "v2-team",
            "required_glosses": ["man"],
            "source_required_glosses": ["man", "ran"],
        },
        {
            **source_records[1],
            "input_version": "v2-team",
            "required_glosses": ["person", "run"],
            "source_required_glosses": ["Aboriginal person", "ran"],
        },
    ]
    manifest = json.loads((output_dir / "input_manifest_v2_team.json").read_text(encoding="utf-8"))
    assert manifest["input_version"] == "v2-team"
    assert manifest["record_count"] == 2
    assert manifest["source_input_hash"] == hashlib.sha256(source_inputs.read_bytes()).hexdigest()
    assert manifest["lexicon_hash"] == hashlib.sha256(lexicon.read_bytes()).hexdigest()
    assert manifest["grammar_cards_hash"] == hashlib.sha256(cards.read_bytes()).hexdigest()
    assert manifest["input_hash"] == hashlib.sha256(bound_path.read_bytes()).hexdigest()
