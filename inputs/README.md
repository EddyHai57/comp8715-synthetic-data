# Controlled Inputs

`controlled_english_v1.jsonl` is the shared frozen `v1` input set. Every
record follows the input schema in `docs/data_contract.md`.

The set contains 16 entries; each `required_glosses` item is covered by a
working lexical record. `input_manifest_v1.json` records its SHA-256 and the
resource hashes against which it was frozen. After freezing, create a new
input version instead of editing the existing file.
