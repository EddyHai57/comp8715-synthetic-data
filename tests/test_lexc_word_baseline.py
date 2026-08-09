import hashlib
import json
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
LEXC_ROOT = PROJECT_ROOT.parent / "references" / "lexc-draft-plan" / "LexC-Gen"
RUN_SCRIPT = PROJECT_ROOT / "scripts" / "run_lexc_word_baseline.py"


def _write_jsonl(path: Path, records: list[dict]) -> None:
    path.write_text("".join(json.dumps(record) + "\n" for record in records), encoding="utf-8")


def test_lexc_word_baseline_uses_snapshot_and_writes_traceable_output(tmp_path: Path) -> None:
    """Replacing the snapshot, LexC loader, or stable mapped-ID trace must fail this test."""
    input_path = tmp_path / "controlled_english_v2_team.jsonl"
    tsv_path = tmp_path / "lexc_en_wbp_v2.tsv"
    normalized_lexicon = tmp_path / "lexicon_v2_team.jsonl"
    cards_path = tmp_path / "grammar_cards_v1.jsonl"
    output_dir = tmp_path / "results" / "lexc-word-v2-team-test-001"
    _write_jsonl(
        input_path,
        [
            {
                "input_id": "enw-v1-001",
                "english_input": "The dog runs.",
                "required_glosses": ["dog"],
                "candidate_card_ids": ["g-v1-001"],
                "input_version": "v2-team",
                "status": "frozen",
            }
        ],
    )
    tsv_path.write_text("dog\tmaliki\n", encoding="utf-8")
    _write_jsonl(
        normalized_lexicon,
        [
            {
                "entry_id": "lex-v2-team-000001",
                "lemma": "maliki",
                "source_gloss": "dog",
            }
        ],
    )
    _write_jsonl(cards_path, [{"card_id": "g-v1-001", "status": "working"}])
    config_path = tmp_path / "lexc.yaml"
    config_path.write_text(
        "\n".join(
            [
                'run_id: "lexc-word-v2-team-test-001"',
                'input_version: "v2-team"',
                f"input_path: {json.dumps(input_path.as_posix())}",
                f"lexicon_tsv_path: {json.dumps(tsv_path.as_posix())}",
                f"normalized_lexicon_path: {json.dumps(normalized_lexicon.as_posix())}",
                f"grammar_cards_path: {json.dumps(cards_path.as_posix())}",
                f"lexc_root: {json.dumps(LEXC_ROOT.as_posix())}",
                "translate_seed: 0",
                'unknown_fallback: "passthrough"',
                f"output_dir: {json.dumps(output_dir.as_posix())}",
                "",
            ]
        ),
        encoding="utf-8",
    )

    completed = subprocess.run(
        [sys.executable, str(RUN_SCRIPT), "--config", str(config_path)],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr
    output_path = output_dir / "lexc_outputs.jsonl"
    output = json.loads(output_path.read_text(encoding="utf-8").strip())
    assert output == {
        "input_id": "enw-v1-001",
        "input_version": "v2-team",
        "output_text": "the maliki runs",
        "run_id": "lexc-word-v2-team-test-001",
        "translated_token_count": 1,
        "unmapped_source_tokens": ["the", "runs"],
        "used_entry_ids": ["lex-v2-team-000001"],
    }
    metadata = json.loads((output_dir / "run_metadata.json").read_text(encoding="utf-8"))
    assert metadata["pipeline"] == "lexc-word-baseline"
    assert metadata["provider"] == "none"
    assert metadata["input_hash"] == hashlib.sha256(input_path.read_bytes()).hexdigest()
    assert metadata["lexicon_hash"] == hashlib.sha256(normalized_lexicon.read_bytes()).hexdigest()
    assert metadata["source_snapshot_hash"] == hashlib.sha256(tsv_path.read_bytes()).hexdigest()
    assert metadata["grammar_cards_hash"] == hashlib.sha256(cards_path.read_bytes()).hexdigest()
    assert metadata["output_path"] == output_path.as_posix()
