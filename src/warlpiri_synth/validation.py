"""Validate saved W+G output structure and resource traces without generation."""

from __future__ import annotations

from collections import Counter
from typing import Any


_FORBIDDEN_OUTPUT_FIELDS = (
    "messages",
    "english_input",
    "lexical_candidates",
    "grammar_cards",
    "api_key",
    "authorization",
)


def _resource_ids(records: list[dict[str, Any]], field: str) -> set[str]:
    return {
        value
        for record in records
        if isinstance((value := record.get(field)), str) and value
    }


def _string_list(record: dict[str, Any], field: str) -> list[str]:
    values = record.get(field)
    return values if isinstance(values, list) and all(isinstance(value, str) for value in values) else []


def validate_wg_records(
    wg_records: list[dict[str, Any]],
    input_records: list[dict[str, Any]],
    lexicon_records: list[dict[str, Any]],
    card_records: list[dict[str, Any]],
) -> dict[str, Any]:
    """Return an auditable structural summary for saved W+G records."""
    expected_ids = _resource_ids(input_records, "input_id")
    lexicon_ids = _resource_ids(lexicon_records, "entry_id")
    card_ids = _resource_ids(card_records, "card_id")
    actual_ids = [record.get("input_id") for record in wg_records if isinstance(record.get("input_id"), str)]
    actual_id_set = set(actual_ids)
    id_counts = Counter(actual_ids)
    unknown_candidate_entry_ids: list[str] = []
    unknown_selected_card_ids: list[str] = []
    used_entry_ids_outside_candidates: list[str] = []
    provider_error_preservation_violations: list[str] = []
    forbidden_field_hits: list[str] = []

    for record in wg_records:
        input_id = record.get("input_id") if isinstance(record.get("input_id"), str) else "<missing-input-id>"
        candidate_ids = _string_list(record, "candidate_entry_ids")
        used_ids = _string_list(record, "used_entry_ids")
        selected_card_ids = _string_list(record, "selected_card_ids")
        unknown_candidate_entry_ids.extend(
            f"{input_id}:{entry_id}" for entry_id in candidate_ids if entry_id not in lexicon_ids
        )
        unknown_selected_card_ids.extend(
            f"{input_id}:{card_id}" for card_id in selected_card_ids if card_id not in card_ids
        )
        used_entry_ids_outside_candidates.extend(
            f"{input_id}:{entry_id}" for entry_id in used_ids if entry_id not in candidate_ids
        )
        if record.get("parse_status") == "provider_error" and (
            record.get("output_text") != "" or used_ids
        ):
            provider_error_preservation_violations.append(input_id)
        forbidden_field_hits.extend(
            f"{input_id}:{field}"
            for field in _FORBIDDEN_OUTPUT_FIELDS
            if field in record
        )

    parse_status_counts = Counter(
        str(record.get("parse_status", "missing")) for record in wg_records
    )
    summary = {
        "record_count": len(wg_records),
        "distinct_input_ids": len(actual_id_set),
        "parse_status_counts": dict(sorted(parse_status_counts.items())),
        "missing_input_ids": sorted(expected_ids - actual_id_set),
        "unexpected_input_ids": sorted(actual_id_set - expected_ids),
        "duplicate_input_ids": sorted(
            input_id for input_id, count in id_counts.items() if count > 1
        ),
        "unknown_candidate_entry_ids": sorted(unknown_candidate_entry_ids),
        "unknown_selected_card_ids": sorted(unknown_selected_card_ids),
        "used_entry_ids_outside_candidates": sorted(used_entry_ids_outside_candidates),
        "provider_error_preservation_violations": sorted(provider_error_preservation_violations),
        "forbidden_field_hits": sorted(forbidden_field_hits),
    }
    summary["valid"] = all(
        not summary[field]
        for field in (
            "missing_input_ids",
            "unexpected_input_ids",
            "duplicate_input_ids",
            "unknown_candidate_entry_ids",
            "unknown_selected_card_ids",
            "used_entry_ids_outside_candidates",
            "provider_error_preservation_violations",
            "forbidden_field_hits",
        )
    )
    return {"valid": summary.pop("valid"), **summary}
