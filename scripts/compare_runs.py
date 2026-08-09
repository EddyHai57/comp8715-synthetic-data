"""Create immutable W-only versus W+G structural comparison artifacts from saved runs."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from warlpiri_synth.evaluation import compare_saved_runs
from warlpiri_synth.io import load_simple_yaml, read_jsonl, sha256_file, write_jsonl


def _require(config: dict[str, str], name: str) -> str:
    value = config.get(name)
    if value is None:
        raise ValueError(f"config is missing {name}")
    return value


def _read_metadata(run_dir: Path) -> dict[str, Any]:
    value = json.loads((run_dir / "run_metadata.json").read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{run_dir / 'run_metadata.json'} is not a JSON object")
    return value


def run(config_path: Path) -> Path:
    config = load_simple_yaml(config_path)
    comparison_id = _require(config, "comparison_id")
    baseline_run_dir = Path(_require(config, "baseline_run_dir"))
    wg_run_dir = Path(_require(config, "wg_run_dir"))
    output_dir = Path(_require(config, "output_dir"))
    if output_dir.exists():
        raise FileExistsError(f"refusing to replace existing comparison directory: {output_dir}")

    summary, cases = compare_saved_runs(
        read_jsonl(baseline_run_dir / "baseline_outputs.jsonl"),
        _read_metadata(baseline_run_dir),
        read_jsonl(wg_run_dir / "wg_outputs.jsonl"),
        _read_metadata(wg_run_dir),
    )
    output_dir.mkdir(parents=True)
    summary = {
        "comparison_id": comparison_id,
        "comparison_config_hash": sha256_file(config_path),
        **summary,
    }
    (output_dir / "comparison_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    write_jsonl(output_dir / "comparison_cases.jsonl", cases)
    return output_dir


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    try:
        output_dir = run(args.config)
    except (FileExistsError, OSError, ValueError, json.JSONDecodeError) as error:
        print(f"comparison failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error
    print(f"comparison saved to {output_dir}")


if __name__ == "__main__":
    main()
