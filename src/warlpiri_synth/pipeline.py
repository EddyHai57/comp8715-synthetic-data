"""Compose retrieval, prompting and provider outcomes into W+G output records."""

from __future__ import annotations

import json
from typing import Any


def _invalid_record(
    input_record: dict[str, Any], context: dict[str, Any], run_id: str, error_type: str
) -> dict[str, Any]:
    return {
        "run_id": run_id,
        "input_id": input_record["input_id"],
        "input_version": input_record["input_version"],
        "output_text": "",
        "candidate_entry_ids": context["candidate_entry_ids"],
        "used_entry_ids": [],
        "selected_card_ids": context["selected_card_ids"],
        "uncertainty": "provider output unavailable",
        "parse_status": "provider_error",
        "provider_error_type": error_type,
    }


def make_wg_record(
    input_record: dict[str, Any], context: dict[str, Any], provider_reply: dict[str, Any], *, run_id: str
) -> dict[str, Any]:
    if provider_reply.get("ok") is not True:
        return _invalid_record(input_record, context, run_id, str(provider_reply.get("error_type", "unknown_error")))
    try:
        parsed = json.loads(provider_reply["content"])
        output_text = parsed["output_text"]
        used_entry_ids = parsed["used_entry_ids"]
        uncertainty = parsed["uncertainty"]
        if (
            not isinstance(output_text, str)
            or not output_text.strip()
            or not isinstance(used_entry_ids, list)
            or not all(isinstance(entry_id, str) for entry_id in used_entry_ids)
            or not isinstance(uncertainty, str)
            or not set(used_entry_ids).issubset(set(context["candidate_entry_ids"]))
        ):
            raise ValueError("invalid structured provider content")
    except (KeyError, TypeError, ValueError, json.JSONDecodeError):
        return _invalid_record(input_record, context, run_id, "invalid_structured_content")
    return {
        "run_id": run_id,
        "input_id": input_record["input_id"],
        "input_version": input_record["input_version"],
        "output_text": output_text,
        "candidate_entry_ids": context["candidate_entry_ids"],
        "used_entry_ids": used_entry_ids,
        "selected_card_ids": context["selected_card_ids"],
        "uncertainty": uncertainty,
        "parse_status": "ok",
        "provider_error_type": None,
    }
