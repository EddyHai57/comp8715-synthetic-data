"""Deterministic lexical and grammar-card retrieval for W+G."""

from __future__ import annotations

from typing import Any


def _matches_for_gloss(gloss: str, lexicon_records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    exact = [
        record
        for record in lexicon_records
        if gloss in record.get("english_glosses", [])
    ]
    folded = gloss.casefold()
    case_insensitive = sorted(
        [
            record
            for record in lexicon_records
            if any(isinstance(value, str) and value.casefold() == folded for value in record.get("english_glosses", []))
        ],
        key=lambda record: str(record["entry_id"]),
    )
    exact_ids = {str(record["entry_id"]) for record in exact}
    return [*sorted(exact, key=lambda record: str(record["entry_id"])), *[record for record in case_insensitive if str(record["entry_id"]) not in exact_ids]]


def retrieve_context(
    input_record: dict[str, Any],
    lexicon_records: list[dict[str, Any]],
    card_records: list[dict[str, Any]],
    *,
    max_candidates_per_gloss: int,
) -> dict[str, Any]:
    if max_candidates_per_gloss < 1:
        raise ValueError("max_candidates_per_gloss must be positive")
    required_glosses = input_record.get("required_glosses")
    candidate_card_ids = input_record.get("candidate_card_ids")
    if not isinstance(required_glosses, list) or not isinstance(candidate_card_ids, list):
        raise ValueError("input record requires required_glosses and candidate_card_ids lists")

    candidate_entries: list[dict[str, Any]] = []
    seen_entry_ids: set[str] = set()
    for gloss in required_glosses:
        if not isinstance(gloss, str):
            raise ValueError("required_glosses must contain strings")
        for entry in _matches_for_gloss(gloss, lexicon_records)[:max_candidates_per_gloss]:
            entry_id = str(entry["entry_id"])
            if entry_id not in seen_entry_ids:
                seen_entry_ids.add(entry_id)
                candidate_entries.append(entry)

    working_cards = {
        str(card["card_id"]): card
        for card in card_records
        if card.get("status") == "working" and isinstance(card.get("card_id"), str)
    }
    selected_card_ids = sorted(str(card_id) for card_id in candidate_card_ids)
    unknown_cards = [card_id for card_id in selected_card_ids if card_id not in working_cards]
    if unknown_cards:
        raise ValueError(f"input references unknown or non-working cards: {', '.join(unknown_cards)}")

    return {
        "candidate_entries": candidate_entries,
        "candidate_entry_ids": [str(entry["entry_id"]) for entry in candidate_entries],
        "selected_cards": [working_cards[card_id] for card_id in selected_card_ids],
        "selected_card_ids": selected_card_ids,
    }
