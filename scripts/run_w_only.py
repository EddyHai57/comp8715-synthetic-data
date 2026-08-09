"""Run the deterministic W-only baseline from a minimal versioned YAML config."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from warlpiri_synth.baseline import build_phrase_index, translate_w_only
from warlpiri_synth.io import load_simple_yaml, read_jsonl, sha256_file, write_jsonl


def _git_value(*args: str) -> str:
    completed = subprocess.run(
        ["git", *args], cwd=PROJECT_ROOT, check=False, capture_output=True, text=True
    )
    return completed.stdout.strip() if completed.returncode == 0 else "unknown"


def _git_worktree_status() -> list[str]:
    status = _git_value("status", "--porcelain=v1")
    return status.splitlines() if status and status != "unknown" else []


def _required_path(config: dict[str, str], name: str) -> Path:
    value = config.get(name)
    if value is None:
        raise ValueError(f"config is missing {name}")
    return Path(value)


def run(config_path: Path) -> Path:
    config = load_simple_yaml(config_path)
    run_id = config.get("run_id")
    input_version = config.get("input_version")
    if not run_id or not input_version:
        raise ValueError("config requires run_id and input_version")

    input_path = _required_path(config, "input_path")
    lexicon_path = _required_path(config, "lexicon_path")
    cards_path = _required_path(config, "grammar_cards_path")
    output_dir = _required_path(config, "output_dir")
    if output_dir.exists():
        raise FileExistsError(f"refusing to replace existing run directory: {output_dir}")

    started_at = datetime.now(timezone.utc).isoformat()
    inputs = read_jsonl(input_path)
    lexicon = read_jsonl(lexicon_path)
    phrase_index = build_phrase_index(lexicon)
    outputs = [
        {"run_id": run_id, **translate_w_only(input_record, phrase_index)}
        for input_record in inputs
    ]
    if any(record["input_version"] != input_version for record in outputs):
        raise ValueError("configured input_version does not match every input record")

    output_dir.mkdir(parents=True)
    completed_at = datetime.now(timezone.utc).isoformat()
    worktree_status = _git_worktree_status()
    metadata: dict[str, Any] = {
        "run_id": run_id,
        "pipeline": "w-only",
        "input_version": input_version,
        "input_hash": sha256_file(input_path),
        "lexicon_hash": sha256_file(lexicon_path),
        "grammar_cards_hash": sha256_file(cards_path),
        "config_hash": sha256_file(config_path),
        "git_commit": _git_value("rev-parse", "HEAD"),
        "git_branch": _git_value("branch", "--show-current"),
        "git_worktree_dirty": bool(worktree_status),
        "git_worktree_status": worktree_status,
        "provider": "none",
        "model": "none",
        "temperature": None,
        "started_at": started_at,
        "completed_at": completed_at,
        "record_count": len(outputs),
        "output_path": (output_dir / "baseline_outputs.jsonl").as_posix(),
    }
    (output_dir / "run_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    write_jsonl(output_dir / "baseline_outputs.jsonl", outputs)
    return output_dir


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    try:
        output_dir = run(args.config)
    except (FileExistsError, ValueError, OSError, json.JSONDecodeError) as error:
        print(f"w-only run failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error
    print(f"w-only run saved to {output_dir}")


if __name__ == "__main__":
    main()
