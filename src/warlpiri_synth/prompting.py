"""Render the versioned JSON-only W+G provider request without network I/O."""

from __future__ import annotations

import json
from typing import Any


PROMPT_VERSION = "wg-prompt-v1"
_SYSTEM_MESSAGE = (
    "Return exactly one JSON object and no Markdown. Use only supplied lexical "
    "entries as support, report the IDs you used, and state uncertainty briefly."
)


def _prompt_entry(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        "entry_id": entry["entry_id"],
        "lemma": entry["lemma"],
        "english_glosses": entry["english_glosses"],
    }


def _prompt_card(card: dict[str, Any]) -> dict[str, Any]:
    return {
        "card_id": card["card_id"],
        "label": card.get("label", ""),
        "instruction": card.get("instruction", ""),
        "positive_pattern": card.get("positive_pattern", ""),
        "failure_conditions": card.get("failure_conditions", []),
    }


def render_wg_request(
    input_record: dict[str, Any], context: dict[str, Any], *, model: str, temperature: float
) -> dict[str, Any]:
    prompt = {
        "prompt_version": PROMPT_VERSION,
        "input_id": input_record["input_id"],
        "english_input": input_record["english_input"],
        "required_glosses": input_record["required_glosses"],
        "lexical_candidates": [_prompt_entry(entry) for entry in context["candidate_entries"]],
        "grammar_cards": [_prompt_card(card) for card in context["selected_cards"]],
        "response_contract": {
            "output_text": "string",
            "used_entry_ids": ["string"],
            "uncertainty": "string",
        },
    }
    return {
        "model": model,
        "temperature": temperature,
        "stream": False,
        "messages": [
            {"role": "system", "content": _SYSTEM_MESSAGE},
            {"role": "user", "content": json.dumps(prompt, ensure_ascii=False, sort_keys=True)},
        ],
    }
