"""Bind the frozen v1 English sentences to exact team-lexicon glosses for v2."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any


INPUT_VERSION = "v2-team"
INPUT_NAME = "controlled_english_v2_team.jsonl"
MANIFEST_NAME = "input_manifest_v2_team.json"
_TOKEN = re.compile(r"[A-Za-z][A-Za-z'-]*")
_FUNCTION_WORDS = frozenset({"a", "an", "and", "at", "by", "for", "from", "in", "of", "on", "the", "to", "with"})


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


def _jsonl_bytes(records: list[dict[str, Any]]) -> bytes:
    return "".join(
        json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
        for record in records
    ).encode("utf-8")


def _write_immutable(path: Path, content: bytes) -> None:
    if path.exists() and path.read_bytes() != content:
        raise FileExistsError(f"refusing to overwrite frozen input binding: {path}")
    if not path.exists():
        path.write_bytes(content)


def _tokens(text: str) -> tuple[str, ...]:
    return tuple(token.casefold() for token in _TOKEN.findall(text))


def _first_phrase_position(sentence_tokens: tuple[str, ...], phrase_tokens: tuple[str, ...]) -> int | None:
    if not phrase_tokens:
        return None
    for position in range(len(sentence_tokens) - len(phrase_tokens) + 1):
        if sentence_tokens[position : position + len(phrase_tokens)] == phrase_tokens:
            return position
    return None


def _select_glosses(input_record: dict[str, Any], lexicon_records: list[dict[str, Any]]) -> list[str]:
    english_input = input_record.get("english_input")
    source_required = input_record.get("required_glosses")
    if not isinstance(english_input, str) or not isinstance(source_required, list):
        raise ValueError("source input requires english_input and required_glosses")
    sentence_tokens = _tokens(english_input)

    available: dict[str, tuple[str, tuple[str, ...], int]] = {}
    for source_order, lexicon_record in enumerate(lexicon_records):
        glosses = lexicon_record.get("english_glosses")
        if not isinstance(glosses, list):
            continue
        for gloss in glosses:
            if not isinstance(gloss, str):
                continue
            phrase_tokens = _tokens(gloss)
            if not phrase_tokens or all(token in _FUNCTION_WORDS for token in phrase_tokens):
                continue
            position = _first_phrase_position(sentence_tokens, phrase_tokens)
            if position is None:
                continue
            folded = gloss.casefold()
            candidate = (gloss, phrase_tokens, position)
            if folded not in available:
                available[folded] = candidate

    selected: list[str] = []
    for gloss in source_required:
        if not isinstance(gloss, str):
            continue
        candidate = available.get(gloss.casefold())
        if candidate is not None and candidate[0] not in selected:
            selected.append(candidate[0])
    remaining = sorted(
        (candidate for candidate in available.values() if candidate[0] not in selected),
        key=lambda candidate: (-len(candidate[1]), candidate[2], candidate[0].casefold()),
    )
    selected.extend(candidate[0] for candidate in remaining[: 3 - len(selected)])
    if not selected:
        input_id = input_record.get("input_id", "<unknown>")
        raise ValueError(f"{input_id}: no exact team-lexicon gloss occurs in the frozen English input")
    return selected[:3]


def build_v2_input_binding(
    source_inputs: Path,
    lexicon_path: Path,
    grammar_cards_path: Path,
    output_dir: Path,
) -> None:
    source_records = _read_jsonl(source_inputs)
    lexicon_records = _read_jsonl(lexicon_path)
    if not source_records:
        raise ValueError("source inputs are empty")

    bound_records: list[dict[str, Any]] = []
    for source_record in source_records:
        source_required = source_record.get("required_glosses")
        if source_record.get("input_version") != "v1" or source_record.get("status") != "frozen":
            raise ValueError("source input binding requires frozen v1 records")
        if not isinstance(source_required, list) or not all(isinstance(gloss, str) for gloss in source_required):
            raise ValueError("source input required_glosses must be a string list")
        bound_records.append(
            {
                **source_record,
                "input_version": INPUT_VERSION,
                "required_glosses": _select_glosses(source_record, lexicon_records),
                "source_required_glosses": source_required,
            }
        )

    input_bytes = _jsonl_bytes(bound_records)
    manifest = {
        "input_version": INPUT_VERSION,
        "path": INPUT_NAME,
        "record_count": len(bound_records),
        "input_hash": hashlib.sha256(input_bytes).hexdigest(),
        "source_input_path": source_inputs.name,
        "source_input_hash": hashlib.sha256(source_inputs.read_bytes()).hexdigest(),
        "lexicon_path": lexicon_path.name,
        "lexicon_hash": hashlib.sha256(lexicon_path.read_bytes()).hexdigest(),
        "grammar_cards_path": grammar_cards_path.name,
        "grammar_cards_hash": hashlib.sha256(grammar_cards_path.read_bytes()).hexdigest(),
        "binding_method": "exact non-function-word team TSV gloss phrase match; source required glosses preferred",
    }
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")

    output_dir.mkdir(parents=True, exist_ok=True)
    _write_immutable(output_dir / INPUT_NAME, input_bytes)
    _write_immutable(output_dir / MANIFEST_NAME, manifest_bytes)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-inputs", type=Path, required=True)
    parser.add_argument("--lexicon", type=Path, required=True)
    parser.add_argument("--grammar-cards", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        build_v2_input_binding(args.source_inputs, args.lexicon, args.grammar_cards, args.output_dir)
    except (FileExistsError, OSError, ValueError, json.JSONDecodeError) as error:
        print(f"v2 input binding build failed: {error}", file=__import__("sys").stderr)
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
