import json
import subprocess
import sys
import types
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RUN_SCRIPT = PROJECT_ROOT / "scripts" / "run_wg.py"
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

import run_wg


def _write_jsonl(path: Path, records: list[dict]) -> None:
    path.write_text("".join(json.dumps(record) + "\n" for record in records), encoding="utf-8")


def test_wg_dry_run_writes_trace_plan_without_provider_call(tmp_path: Path) -> None:
    """A dry run that calls a provider or saves a full request payload must fail this test."""
    lexicon_path = tmp_path / "lexicon.jsonl"
    cards_path = tmp_path / "cards.jsonl"
    inputs_path = tmp_path / "inputs.jsonl"
    output_dir = tmp_path / "results" / "wg-dry-run-v1-test-001"
    _write_jsonl(lexicon_path, [{"entry_id": "lex-v1-n001", "lemma": "yuwarli", "english_glosses": ["dog"]}])
    _write_jsonl(
        cards_path,
        [{"card_id": "g-v1-010", "label": "Grounding", "instruction": "Use entries.", "status": "working"}],
    )
    _write_jsonl(
        inputs_path,
        [{"input_id": "enw-v1-001", "english_input": "The dog ran.", "required_glosses": ["dog"], "candidate_card_ids": ["g-v1-010"], "input_version": "v1", "status": "frozen"}],
    )
    config_path = tmp_path / "wg.yaml"
    config_path.write_text(
        "\n".join(
            [
                'run_id: "wg-v1-test-001"',
                'input_version: "v1"',
                'model: "deepseek-v4-flash"',
                'base_url: "https://api.deepseek.com"',
                "temperature: 0.0",
                "timeout_seconds: 60",
                "max_candidates_per_gloss: 2",
                f"input_path: {json.dumps(inputs_path.as_posix())}",
                f"lexicon_path: {json.dumps(lexicon_path.as_posix())}",
                f"grammar_cards_path: {json.dumps(cards_path.as_posix())}",
                f"dry_run_output_dir: {json.dumps(output_dir.as_posix())}",
                "",
            ]
        ),
        encoding="utf-8",
    )

    completed = subprocess.run(
        [sys.executable, str(RUN_SCRIPT), "--config", str(config_path), "--dry-run", "--max-inputs", "1"],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr
    plan = json.loads((output_dir / "request_plan.jsonl").read_text(encoding="utf-8").strip())
    assert plan == {
        "candidate_entry_ids": ["lex-v1-n001"],
        "input_id": "enw-v1-001",
        "model": "deepseek-v4-flash",
        "prompt_version": "wg-prompt-v1",
        "run_id": "wg-v1-test-001-dry-run",
        "selected_card_ids": ["g-v1-010"],
        "temperature": 0.0,
    }
    metadata = json.loads((output_dir / "run_metadata.json").read_text(encoding="utf-8"))
    assert metadata["pipeline"] == "wg-dry-run"
    assert metadata["provider"] == "not-called"
    assert not (output_dir / "wg_outputs.jsonl").exists()


def test_wg_provider_metadata_captures_start_before_generation(tmp_path: Path, monkeypatch) -> None:
    """Moving the start timestamp after provider generation must fail this test."""
    lexicon_path = tmp_path / "lexicon.jsonl"
    cards_path = tmp_path / "cards.jsonl"
    inputs_path = tmp_path / "inputs.jsonl"
    output_dir = tmp_path / "results" / "wg-v1-test-001"
    _write_jsonl(lexicon_path, [{"entry_id": "lex-v1-n001", "lemma": "yuwarli", "english_glosses": ["dog"]}])
    _write_jsonl(cards_path, [{"card_id": "g-v1-010", "label": "Grounding", "instruction": "Use entries.", "status": "working"}])
    _write_jsonl(
        inputs_path,
        [{"input_id": "enw-v1-001", "english_input": "The dog ran.", "required_glosses": ["dog"], "candidate_card_ids": ["g-v1-010"], "input_version": "v1", "status": "frozen"}],
    )
    config_path = tmp_path / "wg.yaml"
    config_path.write_text(
        "\n".join(
            [
                'run_id: "wg-v1-test-001"',
                'input_version: "v1"',
                'model: "deepseek-v4-flash"',
                'base_url: "https://api.deepseek.com"',
                "temperature: 0.0",
                "timeout_seconds: 60",
                "max_candidates_per_gloss: 2",
                f"input_path: {json.dumps(inputs_path.as_posix())}",
                f"lexicon_path: {json.dumps(lexicon_path.as_posix())}",
                f"grammar_cards_path: {json.dumps(cards_path.as_posix())}",
                f"output_dir: {json.dumps(output_dir.as_posix())}",
                "",
            ]
        ),
        encoding="utf-8",
    )

    state = {"provider_called": False}

    class FakeProvider:
        def __init__(self, *_args, **_kwargs) -> None:
            pass

        def generate(self, _payload):
            state["provider_called"] = True
            return {"ok": True, "content": json.dumps({"output_text": "yuwarli", "used_entry_ids": ["lex-v1-n001"], "uncertainty": "working"})}

    class FakeTimestamp:
        def __init__(self, value: str) -> None:
            self.value = value

        def isoformat(self) -> str:
            return self.value

    class FakeDatetime:
        @staticmethod
        def now(_timezone) -> FakeTimestamp:
            return FakeTimestamp("after-generation" if state["provider_called"] else "before-generation")

    fake_dotenv = types.ModuleType("dotenv")
    fake_dotenv.load_dotenv = lambda: None
    monkeypatch.setitem(sys.modules, "dotenv", fake_dotenv)
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
    monkeypatch.setattr(run_wg, "DeepSeekProvider", FakeProvider)
    monkeypatch.setattr(run_wg, "datetime", FakeDatetime)
    monkeypatch.setattr(run_wg, "_git_value", lambda *_args: "test")
    monkeypatch.setattr(run_wg, "_worktree_status", lambda: [])

    run_wg.run_provider(config_path)

    metadata = json.loads((output_dir / "run_metadata.json").read_text(encoding="utf-8"))
    assert metadata["started_at"] == "before-generation"
    assert metadata["completed_at"] == "after-generation"
