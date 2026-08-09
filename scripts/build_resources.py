"""Normalize candidate Warlpiri resources into immutable v1 JSONL artifacts."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any


LEXICON_RESOURCE_ID = "legacy-warlpiri-lexicon-v1"
GRAMMAR_RESOURCE_ID = "legacy-warlpiri-grammar-cards-v1"
RESOURCE_VERSION = "v1"
_GRAMMATICAL_GLOSS_TAG = re.compile(r"\s+(?:PAST|PRES|INF|[123](?:SG|PL)(?:\s+\w+)?)$")
_CARD_NUMBER = re.compile(r"(\d+)$")


def _jsonl_bytes(records: list[dict[str, Any]]) -> bytes:
    text = "".join(
        json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
        for record in records
    )
    return text.encode("utf-8")


def _gloss_aliases(source_gloss: str) -> list[str]:
    aliases: list[str] = [source_gloss]
    for candidate in source_gloss.split("/"):
        value = candidate.strip()
        if value and value not in aliases:
            aliases.append(value)
        simplified = _GRAMMATICAL_GLOSS_TAG.sub("", value).strip()
        if simplified and simplified not in aliases:
            aliases.append(simplified)
    return aliases


def normalize_lexicon(source_path: Path) -> list[dict[str, Any]]:
    with source_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    required = {"id", "lemma", "english_gloss", "pos", "examples", "confidence"}
    if not rows or rows[0] is None or not required.issubset(rows[0]):
        raise ValueError(f"{source_path} is not a supported legacy lexicon CSV")

    records: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for row in rows:
        source_id = (row["id"] or "").strip()
        if not source_id or source_id.casefold() in seen_ids:
            raise ValueError(f"lexicon source ID must be unique and non-empty: {source_id!r}")
        seen_ids.add(source_id.casefold())

        source_gloss = (row["english_gloss"] or "").strip()
        if not source_gloss:
            raise ValueError(f"lexicon entry {source_id} has no English gloss")
        records.append(
            {
                "entry_id": f"lex-v1-{source_id.casefold()}",
                "lemma": (row["lemma"] or "").strip(),
                "pos": (row["pos"] or "").strip(),
                "english_glosses": _gloss_aliases(source_gloss),
                "source_resource_id": LEXICON_RESOURCE_ID,
                "source_entry_id": source_id,
                "source_gloss": source_gloss,
                "source_examples": (row["examples"] or "").strip(),
                "source_confidence": (row["confidence"] or "").strip(),
            }
        )
    return records


def _card_id(source_card_id: str) -> str:
    match = _CARD_NUMBER.search(source_card_id)
    if match is None:
        raise ValueError(f"grammar-card source ID must end with a number: {source_card_id!r}")
    return f"g-v1-{int(match.group(1)):03d}"


def normalize_cards(source_path: Path) -> list[dict[str, Any]]:
    document = json.loads(source_path.read_text(encoding="utf-8"))
    cards = document.get("cards")
    if not isinstance(cards, list) or not cards:
        raise ValueError(f"{source_path} has no grammar-card list")

    records: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for card in cards:
        source_card_id = str(card.get("id", "")).strip()
        normalized_id = _card_id(source_card_id)
        if normalized_id in seen_ids:
            raise ValueError(f"grammar-card source ID is not unique: {source_card_id!r}")
        seen_ids.add(normalized_id)

        examples = card.get("examples", [])
        positive_pattern = next(
            (
                str(example.get("warlpiri", "")).strip()
                for example in examples
                if isinstance(example, dict) and str(example.get("warlpiri", "")).strip()
            ),
            "",
        )
        required_values = {
            "name": str(card.get("name", "")).strip(),
            "rule": str(card.get("rule", "")).strip(),
            "generation_use": str(card.get("generation_use", "")).strip(),
            "evaluation_use": str(card.get("evaluation_use", "")).strip(),
        }
        if not source_card_id or not positive_pattern or not all(required_values.values()):
            raise ValueError(f"grammar card is missing a required working field: {source_card_id!r}")

        records.append(
            {
                "card_id": normalized_id,
                "label": required_values["name"],
                "applicability": required_values["generation_use"],
                "instruction": required_values["rule"],
                "positive_pattern": positive_pattern,
                "failure_conditions": [required_values["evaluation_use"]],
                "status": "working",
                "source_resource_id": GRAMMAR_RESOURCE_ID,
                "source_card_id": source_card_id,
                "limitations": str(card.get("limitations", "")).strip(),
            }
        )
    return records


def _write_immutable(path: Path, content: bytes) -> None:
    if path.exists() and path.read_bytes() != content:
        raise FileExistsError(f"refusing to overwrite frozen resource with different content: {path}")
    if not path.exists():
        path.write_bytes(content)


def build_resources(source_lexicon: Path, source_cards: Path, output_dir: Path) -> None:
    lexicon_records = normalize_lexicon(source_lexicon)
    card_records = normalize_cards(source_cards)
    output_dir.mkdir(parents=True, exist_ok=True)

    lexicon_name = "lexicon_v1.jsonl"
    cards_name = "grammar_cards_v1.jsonl"
    lexicon_bytes = _jsonl_bytes(lexicon_records)
    cards_bytes = _jsonl_bytes(card_records)
    _write_immutable(output_dir / lexicon_name, lexicon_bytes)
    _write_immutable(output_dir / cards_name, cards_bytes)

    manifest = {
        "resource_version": RESOURCE_VERSION,
        "lexicon": {
            "path": lexicon_name,
            "record_count": len(lexicon_records),
            "sha256": hashlib.sha256(lexicon_bytes).hexdigest(),
            "source_resource_id": LEXICON_RESOURCE_ID,
        },
        "grammar_cards": {
            "path": cards_name,
            "record_count": len(card_records),
            "sha256": hashlib.sha256(cards_bytes).hexdigest(),
            "source_resource_id": GRAMMAR_RESOURCE_ID,
        },
    }
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    _write_immutable(output_dir / "resource_manifest_v1.json", manifest_bytes)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-lexicon", type=Path, required=True)
    parser.add_argument("--source-cards", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    build_resources(args.source_lexicon, args.source_cards, args.output_dir)


if __name__ == "__main__":
    main()
