"""Provider-free W-only lexical baseline."""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Any


_TOKEN = re.compile(r"[A-Za-z][A-Za-z'-]*")


def _tokens(text: str) -> tuple[str, ...]:
    return tuple(token.casefold() for token in _TOKEN.findall(text))


def build_phrase_index(lexicon_records: Iterable[dict[str, Any]]) -> dict[tuple[str, ...], list[dict[str, Any]]]:
    index: dict[tuple[str, ...], list[dict[str, Any]]] = {}
    for record in lexicon_records:
        entry_id = record.get("entry_id")
        lemma = record.get("lemma")
        glosses = record.get("english_glosses")
        if not isinstance(entry_id, str) or not isinstance(lemma, str) or not isinstance(glosses, list):
            raise ValueError("lexicon records require entry_id, lemma and english_glosses")
        for gloss in glosses:
            if not isinstance(gloss, str):
                continue
            phrase = _tokens(gloss)
            if phrase:
                index.setdefault(phrase, []).append(record)
    for candidates in index.values():
        candidates.sort(key=lambda record: str(record["entry_id"]))
    return index


def translate_w_only(input_record: dict[str, Any], phrase_index: dict[tuple[str, ...], list[dict[str, Any]]]) -> dict[str, Any]:
    input_id = input_record.get("input_id")
    input_version = input_record.get("input_version")
    english_input = input_record.get("english_input")
    if not isinstance(input_id, str) or not isinstance(input_version, str) or not isinstance(english_input, str):
        raise ValueError("input record requires input_id, input_version and english_input")

    source_tokens = _tokens(english_input)
    max_phrase_length = max((len(phrase) for phrase in phrase_index), default=0)
    output_tokens: list[str] = []
    used_entry_ids: list[str] = []
    unmapped_source_tokens: list[str] = []
    position = 0
    while position < len(source_tokens):
        matched_record: dict[str, Any] | None = None
        matched_length = 0
        for length in range(min(max_phrase_length, len(source_tokens) - position), 0, -1):
            candidates = phrase_index.get(source_tokens[position : position + length])
            if candidates:
                matched_record = candidates[0]
                matched_length = length
                break
        if matched_record is None:
            token = source_tokens[position]
            output_tokens.append(token)
            unmapped_source_tokens.append(token)
            position += 1
            continue
        output_tokens.append(str(matched_record["lemma"]))
        used_entry_ids.append(str(matched_record["entry_id"]))
        position += matched_length

    return {
        "input_id": input_id,
        "input_version": input_version,
        "output_text": " ".join(output_tokens),
        "used_entry_ids": used_entry_ids,
        "unmapped_source_tokens": unmapped_source_tokens,
    }
