"""Validate a frozen controlled-input set against working Warlpiri resources."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        value = json.loads(line)
        if not isinstance(value, dict):
            raise ValueError(f"{path}:{line_number} is not a JSON object")
        records.append(value)
    return records


def check_input_coverage(
    lexicon_path: Path,
    cards_path: Path,
    inputs_path: Path,
    *,
    expected_input_version: str = "v1",
) -> list[str]:
    lexicon = _read_jsonl(lexicon_path)
    cards = _read_jsonl(cards_path)
    inputs = _read_jsonl(inputs_path)
    known_glosses = {
        gloss.casefold()
        for entry in lexicon
        for gloss in entry.get("english_glosses", [])
        if isinstance(gloss, str) and gloss.strip()
    }
    working_card_ids = {
        str(card.get("card_id", ""))
        for card in cards
        if card.get("status") == "working"
    }

    issues: list[str] = []
    if not 10 <= len(inputs) <= 20:
        issues.append(f"input count must be 10–20, found {len(inputs)}")

    seen_ids: set[str] = set()
    for record in inputs:
        input_id = str(record.get("input_id", "")).strip()
        if not input_id:
            issues.append("input record has no input_id")
            continue
        if input_id in seen_ids:
            issues.append(f"{input_id}: duplicate input_id")
        seen_ids.add(input_id)

        if not isinstance(record.get("english_input"), str) or not record["english_input"].strip():
            issues.append(f"{input_id}: english_input must be non-empty")
        if record.get("input_version") != expected_input_version:
            issues.append(f"{input_id}: input_version must be {expected_input_version}")
        if record.get("status") != "frozen":
            issues.append(f"{input_id}: status must be frozen")

        required_glosses = record.get("required_glosses")
        if not isinstance(required_glosses, list) or not 1 <= len(required_glosses) <= 3:
            issues.append(f"{input_id}: required_glosses must contain 1–3 items")
            continue
        missing_glosses = [
            gloss
            for gloss in required_glosses
            if not isinstance(gloss, str) or gloss.casefold() not in known_glosses
        ]
        if missing_glosses:
            issues.append(f"{input_id}: missing glosses: {', '.join(missing_glosses)}")

        candidate_card_ids = record.get("candidate_card_ids")
        if not isinstance(candidate_card_ids, list) or not candidate_card_ids:
            issues.append(f"{input_id}: candidate_card_ids must name at least one working card")
            continue
        unknown_cards = [card_id for card_id in candidate_card_ids if card_id not in working_card_ids]
        if unknown_cards:
            issues.append(f"{input_id}: unknown or non-working cards: {', '.join(unknown_cards)}")

    return issues


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lexicon", type=Path, required=True)
    parser.add_argument("--cards", type=Path, required=True)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--input-version", default="v1")
    args = parser.parse_args()

    issues = check_input_coverage(
        args.lexicon,
        args.cards,
        args.inputs,
        expected_input_version=args.input_version,
    )
    if issues:
        print("\n".join(issues))
        raise SystemExit(1)
    input_count = len(_read_jsonl(args.inputs))
    print(f"{input_count}/{input_count} inputs covered")


if __name__ == "__main__":
    main()
