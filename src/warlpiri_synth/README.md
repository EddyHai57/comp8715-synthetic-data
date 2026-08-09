# `warlpiri_synth` Module Map

The deterministic W-only baseline, offline W+G preflight components, a
one-input W+G provider smoke and a full saved W+G run are implemented. The
evaluator builds provider-free structural comparison material from the two
saved runs.

- `io.py`: JSONL loading/writing and hashes.
- `baseline.py`: deterministic longest-gloss mapping with source-token trace.
- `retrieval.py`: deterministic lexical and grammar-card selection.
- `prompting.py`: versioned JSON-only request rendering.
- `providers.py`: DeepSeek-compatible transport and safe failures.
- `pipeline.py`: provider outcome to preserved W+G output record.
- `validation.py`: output and trace checks.
- `evaluation.py`: summary and case-table generation.

The module interfaces are defined in `docs/project_architecture.md` before implementation starts.
