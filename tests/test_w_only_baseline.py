import json
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RUN_SCRIPT = PROJECT_ROOT / "scripts" / "run_w_only.py"


def _write_jsonl(path: Path, records: list[dict]) -> None:
    path.write_text("".join(json.dumps(record) + "\n" for record in records), encoding="utf-8")


def _write_run_fixture(tmp_path: Path) -> Path:
    lexicon_path = tmp_path / "lexicon.jsonl"
    cards_path = tmp_path / "cards.jsonl"
    inputs_path = tmp_path / "inputs.jsonl"
    output_dir = tmp_path / "results" / "w-only-v1-test-001"
    _write_jsonl(
        lexicon_path,
        [
            {"entry_id": "lex-v1-n001", "lemma": "yapa", "english_glosses": ["Aboriginal person"]},
            {"entry_id": "lex-v1-v001", "lemma": "nyangu", "english_glosses": ["saw"]},
            {"entry_id": "lex-v1-n002", "lemma": "yuwarli", "english_glosses": ["dog"]},
        ],
    )
    _write_jsonl(cards_path, [{"card_id": "g-v1-010", "status": "working"}])
    _write_jsonl(
        inputs_path,
        [
            {
                "input_id": "enw-v1-001",
                "english_input": "The Aboriginal person saw the dog.",
                "required_glosses": ["Aboriginal person", "saw", "dog"],
                "candidate_card_ids": ["g-v1-010"],
                "input_version": "v1",
                "status": "frozen",
            }
        ],
    )
    config_path = tmp_path / "w_only.yaml"
    config_path.write_text(
        "\n".join(
            [
                'run_id: "w-only-v1-test-001"',
                'input_version: "v1"',
                f"input_path: {json.dumps(inputs_path.as_posix())}",
                f"lexicon_path: {json.dumps(lexicon_path.as_posix())}",
                f"grammar_cards_path: {json.dumps(cards_path.as_posix())}",
                f"output_dir: {json.dumps(output_dir.as_posix())}",
                "",
            ]
        ),
        encoding="utf-8",
    )
    return config_path


def test_w_only_run_preserves_unknown_tokens_and_lexicon_trace(tmp_path: Path) -> None:
    """Dropping an unknown token or a mapped entry ID must fail this test."""
    config_path = _write_run_fixture(tmp_path)

    completed = subprocess.run(
        [sys.executable, str(RUN_SCRIPT), "--config", str(config_path)],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr
    output_path = tmp_path / "results" / "w-only-v1-test-001" / "baseline_outputs.jsonl"
    output = json.loads(output_path.read_text(encoding="utf-8").strip())
    assert output == {
        "input_id": "enw-v1-001",
        "input_version": "v1",
        "output_text": "the yapa nyangu the yuwarli",
        "run_id": "w-only-v1-test-001",
        "unmapped_source_tokens": ["the", "the"],
        "used_entry_ids": ["lex-v1-n001", "lex-v1-v001", "lex-v1-n002"],
    }
    metadata = json.loads((output_path.parent / "run_metadata.json").read_text(encoding="utf-8"))
    assert metadata["pipeline"] == "w-only"
    assert metadata["provider"] == "none"
    assert metadata["model"] == "none"
    assert metadata["record_count"] == 1
    assert metadata["output_path"] == output_path.as_posix()
    assert isinstance(metadata["git_worktree_dirty"], bool)
    assert isinstance(metadata["git_worktree_status"], list)


def test_w_only_run_refuses_to_replace_existing_run_directory(tmp_path: Path) -> None:
    """Replacing an immutable run directory must fail this test."""
    config_path = _write_run_fixture(tmp_path)
    first = subprocess.run([sys.executable, str(RUN_SCRIPT), "--config", str(config_path)], check=False)
    second = subprocess.run([sys.executable, str(RUN_SCRIPT), "--config", str(config_path)], check=False)

    assert first.returncode == 0
    assert second.returncode == 1
