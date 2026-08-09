"""Recompute structural W-only versus W+G comparison material from saved runs."""

from __future__ import annotations

from collections import Counter
from typing import Any


_MATCHED_METADATA_FIELDS = ("input_version", "input_hash", "lexicon_hash", "grammar_cards_hash")
_TRACE_CASE_REQUESTED = 3
_LIMITATION_CASE_REQUESTED = 2


def _require_matching_metadata(baseline_metadata: dict[str, Any], wg_metadata: dict[str, Any]) -> None:
    for field in _MATCHED_METADATA_FIELDS:
        baseline_value = baseline_metadata.get(field)
        wg_value = wg_metadata.get(field)
        if not isinstance(baseline_value, str) or not baseline_value:
            raise ValueError(f"baseline metadata has no valid {field}")
        if baseline_value != wg_value:
            raise ValueError(f"saved runs do not match on {field}")


def _index_unique(records: list[dict[str, Any]], run_label: str) -> dict[str, dict[str, Any]]:
    indexed: dict[str, dict[str, Any]] = {}
    for record in records:
        input_id = record.get("input_id")
        if not isinstance(input_id, str) or not input_id:
            raise ValueError(f"{run_label} record has no valid input_id")
        if input_id in indexed:
            raise ValueError(f"{run_label} contains duplicate input_id {input_id}")
        indexed[input_id] = record
    return indexed


def _traceable_wg_record(record: dict[str, Any]) -> bool:
    output_text = record.get("output_text")
    candidate_ids = record.get("candidate_entry_ids")
    used_ids = record.get("used_entry_ids")
    return (
        record.get("parse_status") == "ok"
        and isinstance(output_text, str)
        and bool(output_text.strip())
        and isinstance(candidate_ids, list)
        and isinstance(used_ids, list)
        and bool(used_ids)
        and all(isinstance(entry_id, str) for entry_id in candidate_ids)
        and all(isinstance(entry_id, str) for entry_id in used_ids)
        and set(used_ids).issubset(set(candidate_ids))
    )


def _unmapped_tokens(record: dict[str, Any]) -> list[str]:
    tokens = record.get("unmapped_source_tokens")
    if not isinstance(tokens, list) or not all(isinstance(token, str) for token in tokens):
        raise ValueError(f"W-only record {record.get('input_id', '<unknown>')} has invalid unmapped_source_tokens")
    return tokens


def _trace_case(input_id: str, baseline_record: dict[str, Any], wg_record: dict[str, Any]) -> dict[str, Any]:
    return {
        "case_id": f"wg-structured-trace-{input_id}",
        "category": "wg_structured_trace",
        "input_id": input_id,
        "evidence": {
            "w_only_output_text": baseline_record.get("output_text", ""),
            "w_only_unmapped_source_tokens": _unmapped_tokens(baseline_record),
            "wg_output_text": wg_record.get("output_text", ""),
            "wg_parse_status": wg_record.get("parse_status"),
            "wg_used_entry_ids": wg_record.get("used_entry_ids", []),
            "wg_selected_card_ids": wg_record.get("selected_card_ids", []),
            "used_ids_subset_of_candidates": True,
        },
    }


def _limitation_case(input_id: str, baseline_record: dict[str, Any], wg_record: dict[str, Any]) -> dict[str, Any]:
    return {
        "case_id": f"w-only-unmapped-limitation-{input_id}",
        "category": "w_only_unmapped_limitation",
        "input_id": input_id,
        "evidence": {
            "w_only_output_text": baseline_record.get("output_text", ""),
            "unmapped_source_tokens": _unmapped_tokens(baseline_record),
            "wg_parse_status": wg_record.get("parse_status"),
            "wg_output_text": wg_record.get("output_text", ""),
            "wg_used_entry_ids": wg_record.get("used_entry_ids", []),
            "wg_selected_card_ids": wg_record.get("selected_card_ids", []),
        },
    }


def compare_saved_runs(
    baseline_records: list[dict[str, Any]],
    baseline_metadata: dict[str, Any],
    wg_records: list[dict[str, Any]],
    wg_metadata: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Compare only saved W-only and W+G records with the same frozen resources."""
    _require_matching_metadata(baseline_metadata, wg_metadata)
    baseline_by_id = _index_unique(baseline_records, "W-only")
    wg_by_id = _index_unique(wg_records, "W+G")
    baseline_ids = set(baseline_by_id)
    wg_ids = set(wg_by_id)
    common_ids = sorted(baseline_ids & wg_ids)
    traceable_ids = [
        input_id for input_id in common_ids if _traceable_wg_record(wg_by_id[input_id])
    ]
    limitation_ids = [
        input_id
        for input_id in common_ids
        if _unmapped_tokens(baseline_by_id[input_id])
    ]
    trace_case_ids = traceable_ids[:_TRACE_CASE_REQUESTED]
    limitation_case_ids = limitation_ids[:_LIMITATION_CASE_REQUESTED]
    status_counts = Counter(
        str(record.get("parse_status", "missing")) for record in wg_by_id.values()
    )
    unmapped_token_count = sum(len(_unmapped_tokens(record)) for record in baseline_by_id.values())
    cases = [
        _trace_case(input_id, baseline_by_id[input_id], wg_by_id[input_id])
        for input_id in trace_case_ids
    ]
    cases.extend(
        _limitation_case(input_id, baseline_by_id[input_id], wg_by_id[input_id])
        for input_id in limitation_case_ids
    )
    summary: dict[str, Any] = {
        "comparison_contract_version": "comparison-v1",
        "baseline_run_id": baseline_metadata.get("run_id"),
        "wg_run_id": wg_metadata.get("run_id"),
        "input_version": baseline_metadata["input_version"],
        "source_hashes": {
            "input_hash": baseline_metadata["input_hash"],
            "lexicon_hash": baseline_metadata["lexicon_hash"],
            "grammar_cards_hash": baseline_metadata["grammar_cards_hash"],
        },
        "input_alignment": {
            "baseline_count": len(baseline_by_id),
            "wg_count": len(wg_by_id),
            "common_count": len(common_ids),
            "baseline_only_ids": sorted(baseline_ids - wg_ids),
            "wg_only_ids": sorted(wg_ids - baseline_ids),
            "exact_match": baseline_ids == wg_ids,
        },
        "w_only_trace": {
            "records_with_unmapped_source_tokens": sum(
                bool(_unmapped_tokens(record)) for record in baseline_by_id.values()
            ),
            "unmapped_source_token_count": unmapped_token_count,
        },
        "wg_structure": {
            "parse_status_counts": dict(sorted(status_counts.items())),
            "records_with_nonempty_output": sum(
                isinstance(record.get("output_text"), str) and bool(record["output_text"].strip())
                for record in wg_by_id.values()
            ),
            "records_with_traceable_used_ids": sum(
                _traceable_wg_record(record) for record in wg_by_id.values()
            ),
            "records_with_selected_cards": sum(
                isinstance(record.get("selected_card_ids"), list) and bool(record["selected_card_ids"])
                for record in wg_by_id.values()
            ),
            "provider_error_records": sum(
                record.get("parse_status") == "provider_error" for record in wg_by_id.values()
            ),
        },
        "case_material": {
            "wg_structured_trace": {
                "requested": _TRACE_CASE_REQUESTED,
                "selected": len(trace_case_ids),
                "sufficient": len(trace_case_ids) == _TRACE_CASE_REQUESTED,
            },
            "w_only_unmapped_limitation": {
                "requested": _LIMITATION_CASE_REQUESTED,
                "selected": len(limitation_case_ids),
                "sufficient": len(limitation_case_ids) == _LIMITATION_CASE_REQUESTED,
            },
        },
    }
    return summary, cases
