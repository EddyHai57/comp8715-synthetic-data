# Data Contract

All pipeline artifacts use UTF-8 JSONL. IDs are stable strings, never array positions. Field additions are backward-compatible; changing a frozen field's meaning requires a new versioned file.

## Controlled input record

```json
{
  "input_id": "enw-v1-001",
  "english_input": "The child sees the dog.",
  "required_glosses": ["child", "see", "dog"],
  "candidate_card_ids": ["g-v1-001"],
  "input_version": "v1",
  "status": "frozen"
}
```

## Lexicon record

```json
{
  "entry_id": "lex-v1-001",
  "lemma": "example",
  "pos": "N",
  "english_glosses": ["example"],
  "source_resource_id": "working-lexicon-v1"
}
```

## Grammar-card record

```json
{
  "card_id": "g-v1-001",
  "label": "short descriptive label",
  "applicability": "when this card applies",
  "instruction": "operational generation or checking instruction",
  "positive_pattern": "what a pass looks like",
  "failure_conditions": ["detectable failure condition"],
  "status": "working"
}
```

## W-only output record

```json
{
  "run_id": "w-only-v1-20260809-001",
  "input_id": "enw-v1-001",
  "output_text": "deterministic baseline output",
  "used_entry_ids": ["lex-v1-001"],
  "unmapped_source_tokens": [],
  "input_version": "v1"
}
```

## W+G output record

```json
{
  "run_id": "wg-v1-20260809-001",
  "input_id": "enw-v1-001",
  "output_text": "provider-produced output",
  "candidate_entry_ids": ["lex-v1-001"],
  "used_entry_ids": ["lex-v1-001"],
  "selected_card_ids": ["g-v1-001"],
  "uncertainty": "none or a short provider-reported note",
  "parse_status": "ok",
  "input_version": "v1"
}
```

## Run metadata

`results/<run_id>/run_metadata.json` must include `run_id`, `pipeline`, `input_version`, `lexicon_hash`, `grammar_cards_hash`, `config_hash`, `git_commit`, `git_branch`, `provider`, `model`, `temperature`, `started_at`, `completed_at` and `record_count`.
