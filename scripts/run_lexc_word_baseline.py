"""Run the LexC TSV word-translation baseline over one frozen project input set."""

from __future__ import annotations

import argparse
import json
import random
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from warlpiri_synth.io import load_simple_yaml, read_jsonl, sha256_file, write_jsonl


def _git_value(*args: str) -> str:
    completed = subprocess.run(
        ["git", *args], cwd=PROJECT_ROOT, check=False, capture_output=True, text=True
    )
    return completed.stdout.strip() if completed.returncode == 0 else "unknown"


def _git_worktree_status() -> list[str]:
    value = _git_value("status", "--porcelain=v1")
    return value.splitlines() if value and value != "unknown" else []


def _require(config: dict[str, str], name: str) -> str:
    value = config.get(name)
    if value is None:
        raise ValueError(f"config is missing {name}")
    return value


def _load_lexc_components(lexc_root: Path):
    if not (lexc_root / "pipeline" / "lexicon.py").is_file():
        raise ValueError(f"LexC checkout is missing pipeline/lexicon.py: {lexc_root}")
    sys.path.insert(0, str(lexc_root))
    from pipeline.lexicon import load_tsv_lexicon
    from pipeline.stages.translate import _pick, _tokenize

    return load_tsv_lexicon, _pick, _tokenize


def _entry_ids_by_source_pair(normalized_lexicon: list[dict[str, Any]]) -> dict[tuple[str, str], list[str]]:
    mapping: dict[tuple[str, str], list[str]] = defaultdict(list)
    for record in normalized_lexicon:
        entry_id = record.get("entry_id")
        source_gloss = record.get("source_gloss")
        source_warlpiri = record.get("source_warlpiri", record.get("lemma"))
        if not all(isinstance(value, str) and value for value in (entry_id, source_gloss, source_warlpiri)):
            raise ValueError("normalized lexicon requires entry_id, source_gloss and source_warlpiri")
        mapping[(source_gloss, source_warlpiri)].append(entry_id)
    for entry_ids in mapping.values():
        entry_ids.sort()
    return mapping


def _translate_record(
    input_record: dict[str, Any],
    lexc_index: dict[str, list[Any]],
    entry_ids_by_source_pair: dict[tuple[str, str], list[str]],
    pick: Any,
    tokenize: Any,
    rng: random.Random,
    unknown_fallback: str,
    run_id: str,
) -> dict[str, Any]:
    input_id = input_record.get("input_id")
    input_version = input_record.get("input_version")
    english_input = input_record.get("english_input")
    if not isinstance(input_id, str) or not isinstance(input_version, str) or not isinstance(english_input, str):
        raise ValueError("input record requires input_id, input_version and english_input")

    output_tokens: list[str] = []
    used_entry_ids: list[str] = []
    unmapped_source_tokens: list[str] = []
    for token in tokenize(english_input):
        candidates = lexc_index.get(token)
        if candidates:
            selected = pick(candidates, rng)
            selected_ids = entry_ids_by_source_pair.get((selected.gloss, selected.wbp), [])
            if not selected_ids:
                raise ValueError(f"LexC candidate has no v2 source mapping: {selected.gloss!r} -> {selected.wbp!r}")
            output_tokens.append(selected.wbp)
            used_entry_ids.append(selected_ids[0])
            continue
        unmapped_source_tokens.append(token)
        if unknown_fallback == "drop":
            continue
        if unknown_fallback == "unk":
            output_tokens.append("<UNK>")
            continue
        output_tokens.append(token)

    return {
        "run_id": run_id,
        "input_id": input_id,
        "input_version": input_version,
        "output_text": " ".join(output_tokens),
        "used_entry_ids": used_entry_ids,
        "unmapped_source_tokens": unmapped_source_tokens,
        "translated_token_count": len(used_entry_ids),
    }


def run(config_path: Path) -> Path:
    config = load_simple_yaml(config_path)
    run_id = _require(config, "run_id")
    input_version = _require(config, "input_version")
    input_path = Path(_require(config, "input_path"))
    tsv_path = Path(_require(config, "lexicon_tsv_path"))
    normalized_lexicon_path = Path(_require(config, "normalized_lexicon_path"))
    cards_path = Path(_require(config, "grammar_cards_path"))
    lexc_root = Path(_require(config, "lexc_root"))
    output_dir = Path(_require(config, "output_dir"))
    unknown_fallback = _require(config, "unknown_fallback")
    if unknown_fallback not in {"passthrough", "drop", "unk"}:
        raise ValueError("unknown_fallback must be passthrough, drop or unk")
    if output_dir.exists():
        raise FileExistsError(f"refusing to replace existing run directory: {output_dir}")

    started_at = datetime.now(timezone.utc).isoformat()
    inputs = read_jsonl(input_path)
    if any(record.get("input_version") != input_version for record in inputs):
        raise ValueError("configured input_version does not match every input record")
    normalized_lexicon = read_jsonl(normalized_lexicon_path)
    load_tsv_lexicon, pick, tokenize = _load_lexc_components(lexc_root)
    lexc_index = load_tsv_lexicon(tsv_path)
    entry_ids_by_source_pair = _entry_ids_by_source_pair(normalized_lexicon)
    rng = random.Random(int(_require(config, "translate_seed")))
    outputs = [
        _translate_record(
            record,
            lexc_index,
            entry_ids_by_source_pair,
            pick,
            tokenize,
            rng,
            unknown_fallback,
            run_id,
        )
        for record in inputs
    ]

    output_dir.mkdir(parents=True)
    completed_at = datetime.now(timezone.utc).isoformat()
    worktree_status = _git_worktree_status()
    output_path = output_dir / "lexc_outputs.jsonl"
    metadata: dict[str, Any] = {
        "run_id": run_id,
        "pipeline": "lexc-word-baseline",
        "input_version": input_version,
        "input_hash": sha256_file(input_path),
        "lexicon_hash": sha256_file(normalized_lexicon_path),
        "source_snapshot_hash": sha256_file(tsv_path),
        "grammar_cards_hash": sha256_file(cards_path),
        "config_hash": sha256_file(config_path),
        "git_commit": _git_value("rev-parse", "HEAD"),
        "git_branch": _git_value("branch", "--show-current"),
        "git_worktree_dirty": bool(worktree_status),
        "git_worktree_status": worktree_status,
        "provider": "none",
        "model": "LexC-Gen TSV word translator",
        "temperature": None,
        "translate_seed": int(_require(config, "translate_seed")),
        "unknown_fallback": unknown_fallback,
        "started_at": started_at,
        "completed_at": completed_at,
        "record_count": len(outputs),
        "output_path": output_path.as_posix(),
    }
    (output_dir / "run_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    write_jsonl(output_path, outputs)
    return output_dir


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    try:
        output_dir = run(args.config)
    except (FileExistsError, OSError, ValueError, json.JSONDecodeError) as error:
        print(f"LexC word baseline failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error
    print(f"LexC word baseline saved to {output_dir}")


if __name__ == "__main__":
    main()
