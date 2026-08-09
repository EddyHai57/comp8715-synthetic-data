# `warlpiri_synth` Module Map

Implementation begins after the bootstrap schema is reviewed.

- `schemas.py`: record-level validation and typed structures.
- `io.py`: JSONL, hashes and run-directory support.
- `baseline.py`: deterministic W-only mapping.
- `retrieval.py`: deterministic lexical and grammar-card selection.
- `prompting.py`: versioned JSON-only request rendering.
- `providers.py`: DeepSeek-compatible transport and failure records.
- `pipeline.py`: W+G batch orchestration.
- `validation.py`: output and trace checks.
- `evaluation.py`: summary and case-table generation.

The module interfaces are defined in `docs/project_architecture.md` before implementation starts.
