"""Create immutable three-method structural comparison material from saved v2 runs."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from warlpiri_synth.io import load_simple_yaml, read_jsonl, sha256_file, write_jsonl
from warlpiri_synth.three_method_comparison import compare_three_saved_runs


def _require(config: dict[str, str], name: str) -> str:
    value = config.get(name)
    if value is None:
        raise ValueError(f"config is missing {name}")
    return value


def _read_metadata(run_dir: Path) -> dict[str, Any]:
    path = run_dir / "run_metadata.json"
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} is not a JSON object")
    return value


def _verify_frozen_bundle(
    summary: dict[str, Any], input_path: Path, lexicon_path: Path, cards_path: Path, config: dict[str, str]
) -> None:
    resource_alignment = summary.get("resource_alignment")
    if not isinstance(resource_alignment, dict):
        raise ValueError("comparison has no resource_alignment")
    expected_paths = {
        "input_hash": input_path,
        "lexicon_hash": lexicon_path,
        "grammar_cards_hash": cards_path,
    }
    for field, path in expected_paths.items():
        if resource_alignment.get(field) != sha256_file(path):
            raise ValueError(f"saved runs do not match configured frozen {field}")
    snapshot_path_value = config.get("lexc_snapshot_path")
    if snapshot_path_value is not None:
        snapshot_path = Path(snapshot_path_value)
        if resource_alignment.get("lexc_source_snapshot_hash") != sha256_file(snapshot_path):
            raise ValueError("LexC run does not match configured frozen TSV snapshot")


def run(config_path: Path) -> Path:
    """Read frozen files and saved outputs only, then write a new immutable comparison directory."""
    config = load_simple_yaml(config_path)
    comparison_id = _require(config, "comparison_id")
    input_path = Path(_require(config, "input_path"))
    lexicon_path = Path(_require(config, "lexicon_path"))
    cards_path = Path(_require(config, "grammar_cards_path"))
    w_only_run_dir = Path(_require(config, "w_only_run_dir"))
    lexc_word_run_dir = Path(_require(config, "lexc_word_run_dir"))
    wg_run_dir = Path(_require(config, "wg_run_dir"))
    output_dir = Path(_require(config, "output_dir"))
    if output_dir.exists():
        raise FileExistsError(f"refusing to replace existing comparison directory: {output_dir}")

    summary, records, cases = compare_three_saved_runs(
        read_jsonl(w_only_run_dir / "baseline_outputs.jsonl"),
        _read_metadata(w_only_run_dir),
        read_jsonl(lexc_word_run_dir / "lexc_outputs.jsonl"),
        _read_metadata(lexc_word_run_dir),
        read_jsonl(wg_run_dir / "wg_outputs.jsonl"),
        _read_metadata(wg_run_dir),
        read_jsonl(input_path),
        read_jsonl(lexicon_path),
        read_jsonl(cards_path),
    )
    _verify_frozen_bundle(summary, input_path, lexicon_path, cards_path, config)
    output_dir.mkdir(parents=True)
    summary = {
        "comparison_id": comparison_id,
        "comparison_config_hash": sha256_file(config_path),
        **summary,
    }
    (output_dir / "three_method_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    write_jsonl(output_dir / "three_method_records.jsonl", records)
    write_jsonl(output_dir / "three_method_cases.jsonl", cases)
    return output_dir


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    try:
        output_dir = run(args.config)
    except (FileExistsError, OSError, ValueError, json.JSONDecodeError) as error:
        print(f"three-method comparison failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error
    print(f"three-method comparison saved to {output_dir}")


if __name__ == "__main__":
    main()
