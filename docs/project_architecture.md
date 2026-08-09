# Project Architecture

## Execution flow

```mermaid
flowchart LR
    I["Frozen controlled English inputs"] --> B["W-only baseline"]
    I --> R["Deterministic lexical retrieval"]
    R --> P["Versioned W+G prompt"]
    G["Selected grammar cards"] --> P
    P --> L["Provider adapter"]
    L --> V["Output and trace validation"]
    B --> E["Comparison evaluator"]
    V --> E
    E --> O["results/run_id summary and cases"]
```

## Component contracts

| Component | Owns | Must not own |
|---|---|---|
| `schemas.py` | record field definitions and validation invariants | retrieval or provider logic |
| `io.py` | JSONL loading/writing, hashes and run-directory layout | language transformation decisions |
| `baseline.py` | deterministic W-only output from supplied lexical records | API calls or grammar-card selection |
| `retrieval.py` | deterministic matching and ordered candidate IDs | prompt text or provider transport |
| `prompting.py` | render a versioned JSON-only request from supplied IDs | network I/O |
| `providers.py` | provider request/response transport and safe errors | retrieval policy or metric calculation |
| `pipeline.py` | run one input or a batch through W+G components | metric definitions |
| `validation.py` | schema, trace and grammar-card check execution | free-form quality claims |
| `evaluation.py` | summaries and case-table construction from saved outputs | generation or provider calls |
| `scripts/` | thin CLI wiring | duplicate domain logic |

## Immutable boundaries

1. An input version is frozen before either pipeline is run.
2. A result directory is append-only after its `run_metadata.json` is written.
3. Evaluation reads saved output files; it never silently re-runs generation.
4. Provider response parsing must produce a structured result or a recorded failure record. It must not discard the input.

## Parallel-development boundary

The bootstrap branch defines `docs/data_contract.md`, `configs/` names and the module map. Once merged:

- `feat/w-only-baseline` owns `baseline.py`, W-only scripts and their tests.
- `feat/wg-pipeline` owns retrieval, prompting, provider, pipeline and validation tests.
- Both branches may read schemas but may not independently change shared field names.
- `analysis/comparison` begins only after both output formats are stable.
