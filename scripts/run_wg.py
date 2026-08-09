"""Run a safe W+G dry-run, or an explicitly authorized DeepSeek provider run."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from warlpiri_synth.io import load_simple_yaml, read_jsonl, sha256_file, write_jsonl
from warlpiri_synth.pipeline import make_wg_record
from warlpiri_synth.prompting import PROMPT_VERSION, render_wg_request
from warlpiri_synth.providers import DeepSeekProvider
from warlpiri_synth.retrieval import retrieve_context


MODEL = "deepseek-v4-flash"


def _git_value(*args: str) -> str:
    completed = subprocess.run(
        ["git", *args], cwd=PROJECT_ROOT, check=False, capture_output=True, text=True
    )
    return completed.stdout.strip() if completed.returncode == 0 else "unknown"


def _worktree_status() -> list[str]:
    value = _git_value("status", "--porcelain=v1")
    return value.splitlines() if value and value != "unknown" else []


def _require(config: dict[str, str], name: str) -> str:
    value = config.get(name)
    if value is None:
        raise ValueError(f"config is missing {name}")
    return value


def _limit_inputs(inputs: list[dict[str, Any]], max_inputs: int | None) -> list[dict[str, Any]]:
    if max_inputs is None:
        return inputs
    if max_inputs < 1 or max_inputs > len(inputs):
        raise ValueError(f"max_inputs must be between 1 and {len(inputs)}")
    return inputs[:max_inputs]


def _common(config_path: Path) -> tuple[dict[str, str], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    config = load_simple_yaml(config_path)
    if _require(config, "model") != MODEL:
        raise ValueError(f"model must be {MODEL}")
    inputs = read_jsonl(Path(_require(config, "input_path")))
    lexicon = read_jsonl(Path(_require(config, "lexicon_path")))
    cards = read_jsonl(Path(_require(config, "grammar_cards_path")))
    return config, inputs, lexicon, cards


def _metadata(
    *,
    config: dict[str, str],
    config_path: Path,
    pipeline: str,
    run_id: str,
    output_path: Path,
    provider: str,
    record_count: int,
    started_at: str,
    completed_at: str,
) -> dict[str, Any]:
    status = _worktree_status()
    return {
        "run_id": run_id,
        "pipeline": pipeline,
        "input_version": _require(config, "input_version"),
        "input_hash": sha256_file(Path(_require(config, "input_path"))),
        "lexicon_hash": sha256_file(Path(_require(config, "lexicon_path"))),
        "grammar_cards_hash": sha256_file(Path(_require(config, "grammar_cards_path"))),
        "config_hash": sha256_file(config_path),
        "git_commit": _git_value("rev-parse", "HEAD"),
        "git_branch": _git_value("branch", "--show-current"),
        "git_worktree_dirty": bool(status),
        "git_worktree_status": status,
        "provider": provider,
        "model": MODEL,
        "temperature": float(_require(config, "temperature")),
        "started_at": started_at,
        "completed_at": completed_at,
        "record_count": record_count,
        "output_path": output_path.as_posix(),
    }


def _write_metadata(output_dir: Path, metadata: dict[str, Any]) -> None:
    output_dir.mkdir(parents=True)
    (output_dir / "run_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )


def run_dry(config_path: Path, *, max_inputs: int | None = None) -> Path:
    started_at = datetime.now(timezone.utc).isoformat()
    config, inputs, lexicon, cards = _common(config_path)
    output_dir = Path(_require(config, "dry_run_output_dir"))
    if output_dir.exists():
        raise FileExistsError(f"refusing to replace existing run directory: {output_dir}")
    run_id = f"{_require(config, 'run_id')}-dry-run"
    max_candidates = int(_require(config, "max_candidates_per_gloss"))
    temperature = float(_require(config, "temperature"))
    plans: list[dict[str, Any]] = []
    for input_record in _limit_inputs(inputs, max_inputs):
        context = retrieve_context(input_record, lexicon, cards, max_candidates_per_gloss=max_candidates)
        render_wg_request(input_record, context, model=MODEL, temperature=temperature)
        plans.append(
            {
                "run_id": run_id,
                "input_id": input_record["input_id"],
                "candidate_entry_ids": context["candidate_entry_ids"],
                "selected_card_ids": context["selected_card_ids"],
                "model": MODEL,
                "temperature": temperature,
                "prompt_version": PROMPT_VERSION,
            }
        )
    completed_at = datetime.now(timezone.utc).isoformat()
    metadata = _metadata(
        config=config,
        config_path=config_path,
        pipeline="wg-dry-run",
        run_id=run_id,
        output_path=output_dir / "request_plan.jsonl",
        provider="not-called",
        record_count=len(plans),
        started_at=started_at,
        completed_at=completed_at,
    )
    _write_metadata(output_dir, metadata)
    write_jsonl(output_dir / "request_plan.jsonl", plans)
    return output_dir


def run_provider(config_path: Path, *, max_inputs: int | None = None) -> Path:
    """Run sequential provider generation. Call only after explicit user approval."""
    from dotenv import load_dotenv

    started_at = datetime.now(timezone.utc).isoformat()
    config, inputs, lexicon, cards = _common(config_path)
    output_dir = Path(_require(config, "output_dir"))
    if output_dir.exists():
        raise FileExistsError(f"refusing to replace existing run directory: {output_dir}")
    load_dotenv()
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        raise ValueError("DEEPSEEK_API_KEY is not available")
    provider = DeepSeekProvider(
        api_key,
        base_url=_require(config, "base_url"),
        timeout_seconds=float(_require(config, "timeout_seconds")),
    )
    run_id = _require(config, "run_id")
    max_candidates = int(_require(config, "max_candidates_per_gloss"))
    temperature = float(_require(config, "temperature"))
    records: list[dict[str, Any]] = []
    for input_record in _limit_inputs(inputs, max_inputs):
        context = retrieve_context(input_record, lexicon, cards, max_candidates_per_gloss=max_candidates)
        payload = render_wg_request(input_record, context, model=MODEL, temperature=temperature)
        records.append(make_wg_record(input_record, context, provider.generate(payload), run_id=run_id))
    completed_at = datetime.now(timezone.utc).isoformat()
    metadata = _metadata(
        config=config,
        config_path=config_path,
        pipeline="w+g",
        run_id=run_id,
        output_path=output_dir / "wg_outputs.jsonl",
        provider="deepseek",
        record_count=len(records),
        started_at=started_at,
        completed_at=completed_at,
    )
    _write_metadata(output_dir, metadata)
    write_jsonl(output_dir / "wg_outputs.jsonl", records)
    return output_dir


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true", help="Write only a retrieval/prompt trace plan (default).")
    parser.add_argument("--execute-provider", action="store_true", help="Call DeepSeek sequentially after explicit approval.")
    parser.add_argument("--max-inputs", type=int, help="Limit a dry run or a provider smoke run to the first N frozen inputs.")
    args = parser.parse_args()
    if args.dry_run and args.execute_provider:
        parser.error("choose either --dry-run or --execute-provider")
    try:
        output_dir = (
            run_provider(args.config, max_inputs=args.max_inputs)
            if args.execute_provider
            else run_dry(args.config, max_inputs=args.max_inputs)
        )
    except (FileExistsError, ValueError, OSError, json.JSONDecodeError) as error:
        print(f"w+g run failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error
    print(f"w+g run saved to {output_dir}")


if __name__ == "__main__":
    main()
