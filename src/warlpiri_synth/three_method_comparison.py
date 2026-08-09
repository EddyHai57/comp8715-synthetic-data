"""Build a saved-only structural comparison for W-only, W+G, and LexC word output."""

from __future__ import annotations

from collections import Counter
from typing import Any

from warlpiri_synth.validation import validate_wg_records


_MATCHED_METADATA_FIELDS = ("input_version", "input_hash", "lexicon_hash", "grammar_cards_hash")
_TRACE_CASE_LIMIT = 2


def _index_unique(records: list[dict[str, Any]], label: str) -> dict[str, dict[str, Any]]:
    indexed: dict[str, dict[str, Any]] = {}
    for record in records:
        input_id = record.get("input_id")
        if not isinstance(input_id, str) or not input_id:
            raise ValueError(f"{label} record has no valid input_id")
        if input_id in indexed:
            raise ValueError(f"{label} contains duplicate input_id {input_id}")
        indexed[input_id] = record
    return indexed


def _require_matching_metadata(metadata_by_method: dict[str, dict[str, Any]]) -> dict[str, str]:
    aligned: dict[str, str] = {}
    for field in _MATCHED_METADATA_FIELDS:
        values: dict[str, str] = {}
        for method, metadata in metadata_by_method.items():
            value = metadata.get(field)
            if not isinstance(value, str) or not value:
                raise ValueError(f"{method} metadata has no valid {field}")
            values[method] = value
        if len(set(values.values())) != 1:
            raise ValueError(f"saved three-method runs do not match on {field}")
        aligned[field] = next(iter(values.values()))
    return aligned


def _require_input_versions(records: list[dict[str, Any]], label: str, expected: str) -> None:
    invalid_ids = sorted(
        str(record.get("input_id", "<missing-input-id>"))
        for record in records
        if record.get("input_version") != expected
    )
    if invalid_ids:
        raise ValueError(f"{label} records do not match input_version {expected}: {invalid_ids}")


def _string_list(record: dict[str, Any], field: str) -> list[str]:
    value = record.get(field)
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ValueError(f"{record.get('input_id', '<unknown>')} has invalid {field}")
    return value


def _output_text(record: dict[str, Any], field: str = "output_text") -> str:
    value = record.get(field)
    if not isinstance(value, str):
        raise ValueError(f"{record.get('input_id', '<unknown>')} has invalid {field}")
    return value


def _traceable_wg_record(record: dict[str, Any]) -> bool:
    if record.get("parse_status") != "ok" or not _output_text(record).strip():
        return False
    candidate_ids = _string_list(record, "candidate_entry_ids")
    used_ids = _string_list(record, "used_entry_ids")
    return bool(used_ids) and set(used_ids).issubset(set(candidate_ids))


def _lexical_counts(records: list[dict[str, Any]]) -> dict[str, int]:
    unmapped_tokens = [_string_list(record, "unmapped_source_tokens") for record in records]
    used_ids = [_string_list(record, "used_entry_ids") for record in records]
    return {
        "record_count": len(records),
        "records_with_nonempty_output": sum(bool(_output_text(record).strip()) for record in records),
        "records_with_used_entry_ids": sum(bool(ids) for ids in used_ids),
        "records_with_unmapped_source_tokens": sum(bool(tokens) for tokens in unmapped_tokens),
        "unmapped_source_token_count": sum(len(tokens) for tokens in unmapped_tokens),
    }


def _public_lexical_record(record: dict[str, Any], *, include_translated_count: bool) -> dict[str, Any]:
    value = {
        "output_text": _output_text(record),
        "used_entry_ids": _string_list(record, "used_entry_ids"),
        "unmapped_source_tokens": _string_list(record, "unmapped_source_tokens"),
    }
    if include_translated_count:
        translated_count = record.get("translated_token_count")
        if not isinstance(translated_count, int) or translated_count < 0:
            raise ValueError(f"{record.get('input_id', '<unknown>')} has invalid translated_token_count")
        value["translated_token_count"] = translated_count
    return value


def _public_wg_record(record: dict[str, Any]) -> dict[str, Any]:
    status = record.get("parse_status")
    if not isinstance(status, str) or not status:
        raise ValueError(f"{record.get('input_id', '<unknown>')} has invalid parse_status")
    error_type = record.get("provider_error_type")
    if error_type is not None and not isinstance(error_type, str):
        raise ValueError(f"{record.get('input_id', '<unknown>')} has invalid provider_error_type")
    return {
        "parse_status": status,
        "output_text": _output_text(record),
        "candidate_entry_ids": _string_list(record, "candidate_entry_ids"),
        "used_entry_ids": _string_list(record, "used_entry_ids"),
        "selected_card_ids": _string_list(record, "selected_card_ids"),
        "provider_error_type": error_type,
    }


def _trace_case(record: dict[str, Any]) -> dict[str, Any]:
    return {
        "case_id": f"three-method-trace-{record['input_id']}",
        "category": "three_method_trace",
        "input_id": record["input_id"],
        "english_input": record["english_input"],
        "evidence": {
            "w_only": record["w_only"],
            "lexc_word": record["lexc_word"],
            "wg": record["wg"],
            "wg_used_ids_subset_of_candidates": True,
        },
    }


def _provider_error_case(record: dict[str, Any]) -> dict[str, Any]:
    return {
        "case_id": f"wg-provider-error-{record['input_id']}",
        "category": "wg_provider_error",
        "input_id": record["input_id"],
        "english_input": record["english_input"],
        "evidence": {
            "w_only": record["w_only"],
            "lexc_word": record["lexc_word"],
            "wg": record["wg"],
        },
    }


def compare_three_saved_runs(
    w_only_records: list[dict[str, Any]],
    w_only_metadata: dict[str, Any],
    lexc_word_records: list[dict[str, Any]],
    lexc_word_metadata: dict[str, Any],
    wg_records: list[dict[str, Any]],
    wg_metadata: dict[str, Any],
    input_records: list[dict[str, Any]],
    lexicon_records: list[dict[str, Any]],
    grammar_card_records: list[dict[str, Any]],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    """Compare three saved v2 methods without generation or linguistic-quality scoring."""
    metadata_by_method = {
        "w_only": w_only_metadata,
        "lexc_word": lexc_word_metadata,
        "wg": wg_metadata,
    }
    resource_alignment = _require_matching_metadata(metadata_by_method)
    source_snapshot_hash = lexc_word_metadata.get("source_snapshot_hash")
    if not isinstance(source_snapshot_hash, str) or not source_snapshot_hash:
        raise ValueError("lexc_word metadata has no valid source_snapshot_hash")
    resource_alignment["lexc_source_snapshot_hash"] = source_snapshot_hash
    expected_version = resource_alignment["input_version"]
    for label, records in (
        ("frozen input", input_records),
        ("W-only", w_only_records),
        ("LexC word", lexc_word_records),
        ("W+G", wg_records),
    ):
        _require_input_versions(records, label, expected_version)

    input_by_id = _index_unique(input_records, "frozen input")
    w_only_by_id = _index_unique(w_only_records, "W-only")
    lexc_by_id = _index_unique(lexc_word_records, "LexC word")
    wg_by_id = _index_unique(wg_records, "W+G")
    expected_ids = set(input_by_id)
    w_only_ids = set(w_only_by_id)
    lexc_ids = set(lexc_by_id)
    wg_ids = set(wg_by_id)
    all_exact_match = all(ids == expected_ids for ids in (w_only_ids, lexc_ids, wg_ids))

    validator_summary = validate_wg_records(
        wg_records, input_records, lexicon_records, grammar_card_records
    )
    if not validator_summary["valid"]:
        raise ValueError(f"saved W+G run violates validator contract: {validator_summary}")

    records: list[dict[str, Any]] = []
    for input_id in sorted(expected_ids):
        if input_id not in w_only_by_id or input_id not in lexc_by_id or input_id not in wg_by_id:
            continue
        input_record = input_by_id[input_id]
        english_input = input_record.get("english_input")
        if not isinstance(english_input, str):
            raise ValueError(f"frozen input {input_id} has invalid english_input")
        records.append(
            {
                "input_id": input_id,
                "english_input": english_input,
                "w_only": _public_lexical_record(w_only_by_id[input_id], include_translated_count=False),
                "lexc_word": _public_lexical_record(lexc_by_id[input_id], include_translated_count=True),
                "wg": _public_wg_record(wg_by_id[input_id]),
            }
        )

    w_only_counts = _lexical_counts(w_only_records)
    lexc_counts = _lexical_counts(lexc_word_records)
    lexc_counts["translated_token_count"] = sum(
        _public_lexical_record(record, include_translated_count=True)["translated_token_count"]
        for record in lexc_word_records
    )
    wg_status_counts = Counter(str(record.get("parse_status", "missing")) for record in wg_records)
    wg_counts = {
        "record_count": len(wg_records),
        "records_with_nonempty_output": sum(bool(_output_text(record).strip()) for record in wg_records),
        "records_with_candidate_entry_ids": sum(
            bool(_string_list(record, "candidate_entry_ids")) for record in wg_records
        ),
        "records_with_selected_card_ids": sum(
            bool(_string_list(record, "selected_card_ids")) for record in wg_records
        ),
        "records_with_traceable_used_entry_ids": sum(
            _traceable_wg_record(record) for record in wg_records
        ),
        "parse_status_counts": dict(sorted(wg_status_counts.items())),
        "provider_error_records": sum(
            record.get("parse_status") == "provider_error" for record in wg_records
        ),
    }
    methods = {
        "w_only": {
            "run_id": w_only_metadata.get("run_id"),
            "role": "primary_ablation_baseline",
            "mechanism": "project deterministic lexical substitution",
            "provider": w_only_metadata.get("provider"),
            "actual_grammar_card_use": False,
            **w_only_counts,
        },
        "wg": {
            "run_id": wg_metadata.get("run_id"),
            "role": "primary_ablation_treatment",
            "mechanism": "lexical retrieval plus selected grammar cards then provider generation",
            "provider": wg_metadata.get("provider"),
            "model": wg_metadata.get("model"),
            "temperature": wg_metadata.get("temperature"),
            "actual_grammar_card_use": True,
            **wg_counts,
        },
        "lexc_word": {
            "run_id": lexc_word_metadata.get("run_id"),
            "role": "secondary_dictionary_style_baseline",
            "mechanism": "LexC TSV loader seeded token-level dictionary substitution",
            "provider": lexc_word_metadata.get("provider"),
            "actual_grammar_card_use": False,
            "translate_seed": lexc_word_metadata.get("translate_seed"),
            "unknown_fallback": lexc_word_metadata.get("unknown_fallback"),
            **lexc_counts,
        },
    }
    trace_records = [record for record in records if _traceable_wg_record(wg_by_id[record["input_id"]])]
    provider_error_records = [
        record for record in records if record["wg"]["parse_status"] == "provider_error"
    ]
    cases = [
        _trace_case(record) for record in trace_records[:_TRACE_CASE_LIMIT]
    ] + [_provider_error_case(record) for record in provider_error_records]
    summary: dict[str, Any] = {
        "comparison_contract_version": "three-method-comparison-v1",
        "run_ids": {
            "w_only": w_only_metadata.get("run_id"),
            "lexc_word": lexc_word_metadata.get("run_id"),
            "wg": wg_metadata.get("run_id"),
        },
        "resource_alignment": resource_alignment,
        "input_alignment": {
            "expected_count": len(expected_ids),
            "w_only_count": len(w_only_ids),
            "lexc_word_count": len(lexc_ids),
            "wg_count": len(wg_ids),
            "w_only_only_ids": sorted(w_only_ids - lexc_ids - wg_ids),
            "lexc_word_only_ids": sorted(lexc_ids - w_only_ids - wg_ids),
            "wg_only_ids": sorted(wg_ids - w_only_ids - lexc_ids),
            "all_exact_match": all_exact_match,
        },
        "methods": methods,
        "wg_validator_summary": validator_summary,
        "case_material": {
            "three_method_trace": {
                "selected": min(len(trace_records), _TRACE_CASE_LIMIT),
                "available": len(trace_records),
            },
            "wg_provider_error": {
                "selected": len(provider_error_records),
                "available": len(provider_error_records),
            },
        },
    }
    return summary, records, cases
