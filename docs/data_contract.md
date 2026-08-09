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

When a provider call or structured parse fails, the record is still written
with the input ID, candidate and selected resource IDs, `parse_status` set to
`provider_error`, empty `output_text` and `used_entry_ids`, plus a safe
`provider_error_type`. It must not include credentials or the full request
payload.

## Run metadata

`results/<run_id>/run_metadata.json` must include `run_id`, `pipeline`,
`input_version`, `input_hash`, `lexicon_hash`, `grammar_cards_hash`,
`config_hash`, `git_commit`, `git_branch`, `git_worktree_dirty`,
`git_worktree_status`, `provider`, `model`, `temperature`, `started_at`,
`completed_at`, `record_count` and `output_path`.

## Working resource version v1

The first controlled experiment consumes `resources/lexicon_v1.jsonl` and
`resources/grammar_cards_v1.jsonl`. `resource_manifest_v1.json` is the
authoritative record of their file names, record counts and SHA-256 hashes.

`lexicon_v1.jsonl` adds `source_entry_id`, `source_gloss`,
`source_examples` and `source_confidence` to preserve the normalization
trace. Its stable IDs are `lex-v1-<lowercase-source-id>`.

`grammar_cards_v1.jsonl` adds `source_card_id`, `source_resource_id` and
`limitations`. Its stable IDs are `g-v1-<three-digit-source-number>`; every
card in this first working set has `status: "working"`, not `verified`.

## Controlled input version v1

`inputs/controlled_english_v1.jsonl` is frozen against the `v1` working
resources. Its record count and SHA-256, plus the resource hashes used during
coverage checking, are recorded in `inputs/input_manifest_v1.json`. A run
must retain the `input_version` and should also retain this input hash in its
metadata; an edited frozen file requires a new input version.

## Recomputed comparison artifacts

`scripts/compare_runs.py` reads two saved run directories only: one W-only
directory containing `baseline_outputs.jsonl` and one W+G directory containing
`wg_outputs.jsonl`. It must reject runs with different `input_version`,
`input_hash`, `lexicon_hash` or `grammar_cards_hash`, and it must not make a
provider call.

The immutable comparison directory contains:

- `comparison_summary.json`: `comparison_id`, its config hash, the two source
  run IDs, matching source hashes, input-set alignment, W-only unmapped-token
  trace counts, W+G parse/trace structure counts and requested-versus-selected
  case counts.
- `comparison_cases.jsonl`: up to three `wg_structured_trace` rows and up to
  two `w_only_unmapped_limitation` rows. Each row retains its input ID and
  exact saved-output evidence. A structural trace row requires W+G
  `parse_status: "ok"`, non-empty output and non-empty `used_entry_ids` that
  are all present in that record's `candidate_entry_ids`.

These artifacts describe saved-record structure and resource traceability;
they do not establish language quality.

## Saved W+G structural validation

`scripts/validate_wg_run.py` is a read-only validator for one saved W+G run.
It consumes the output JSONL plus the frozen input, lexicon and grammar-card
JSONL files and returns a JSON summary. A valid result has exact input-set
alignment, no duplicate input IDs, no unknown candidate/card IDs, no used IDs
outside each record's candidates, correct preserved provider-error records and
no persisted request or credential fields. The validator never creates output
files or performs provider I/O.
