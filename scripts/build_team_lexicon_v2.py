"""Snapshot and normalize the team-provided LexC EN-to-Warlpiri TSV as v2."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


RESOURCE_ID = "team-provided-warlpiri-lexc-tsv-v2"
RESOURCE_VERSION = "v2"
RESOURCE_CLASSIFICATION = "team-provided working lexicon"
LICENSE_STATUS = "unconfirmed"
SNAPSHOT_NAME = "lexc_en_wbp_v2.tsv"
LEXICON_NAME = "lexicon_v2_team.jsonl"
MANIFEST_NAME = "resource_manifest_v2_team.json"


def _jsonl_bytes(records: list[dict[str, Any]]) -> bytes:
    return "".join(
        json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
        for record in records
    ).encode("utf-8")


def _write_immutable(path: Path, content: bytes) -> None:
    if path.exists() and path.read_bytes() != content:
        raise FileExistsError(f"refusing to overwrite frozen resource: {path}")
    if not path.exists():
        path.write_bytes(content)


def normalize_team_tsv(source_bytes: bytes) -> list[dict[str, Any]]:
    """Return one stable project record for each non-blank TSV source line."""
    try:
        source_text = source_bytes.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ValueError("team TSV must be UTF-8") from error

    records: list[dict[str, Any]] = []
    for line_number, raw_line in enumerate(source_text.splitlines(), start=1):
        if not raw_line.strip():
            continue
        columns = raw_line.split("\t")
        if len(columns) != 2:
            raise ValueError(f"team TSV line {line_number} must contain exactly two tab-separated fields")
        source_english, source_warlpiri = columns
        english_gloss = source_english.strip()
        lemma = source_warlpiri.strip()
        if not english_gloss or not lemma:
            raise ValueError(f"team TSV line {line_number} must have non-empty English and Warlpiri fields")

        sequence = len(records) + 1
        records.append(
            {
                "entry_id": f"lex-v2-team-{sequence:06d}",
                "lemma": lemma,
                "pos": "unknown",
                "english_glosses": [english_gloss],
                "source_resource_id": RESOURCE_ID,
                "source_entry_id": f"lexc-en-wbp-line-{line_number:06d}",
                "source_line_number": line_number,
                "source_gloss": english_gloss,
                "source_examples": "",
                "source_confidence": "not-provided",
                "source_english": source_english,
                "source_warlpiri": source_warlpiri,
            }
        )
    if not records:
        raise ValueError("team TSV has no usable records")
    return records


def build_team_lexicon(source_tsv: Path, source_relative_path: str, output_dir: Path) -> None:
    source_bytes = source_tsv.read_bytes()
    records = normalize_team_tsv(source_bytes)
    lexicon_bytes = _jsonl_bytes(records)
    manifest = {
        "resource_version": RESOURCE_VERSION,
        "resource_classification": RESOURCE_CLASSIFICATION,
        "license_status": LICENSE_STATUS,
        "source_snapshot": {
            "path": SNAPSHOT_NAME,
            "record_count": len(records),
            "sha256": hashlib.sha256(source_bytes).hexdigest(),
            "source_relative_path": source_relative_path,
        },
        "lexicon": {
            "path": LEXICON_NAME,
            "record_count": len(records),
            "sha256": hashlib.sha256(lexicon_bytes).hexdigest(),
            "source_resource_id": RESOURCE_ID,
        },
    }
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")

    output_dir.mkdir(parents=True, exist_ok=True)
    _write_immutable(output_dir / SNAPSHOT_NAME, source_bytes)
    _write_immutable(output_dir / LEXICON_NAME, lexicon_bytes)
    _write_immutable(output_dir / MANIFEST_NAME, manifest_bytes)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-tsv", type=Path, required=True)
    parser.add_argument("--source-relative-path", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        build_team_lexicon(args.source_tsv, args.source_relative_path, args.output_dir)
    except (FileExistsError, OSError, ValueError) as error:
        print(f"v2 team lexicon build failed: {error}", file=__import__("sys").stderr)
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
