# COMP8715 Synthetic Data Methodologies

This repository is the long-lived public workspace for the COMP8715 team's work on synthetic-data methodologies. Its first executable milestone is an **MTOB-inspired English-to-Warlpiri prototype** that compares a lexical `W-only` baseline with a `W+G` pipeline, where `G` is a selected set of grammar cards.

## Current milestone

The initial experiment is deliberately small and auditable:

```text
controlled English inputs
        ├── W-only: deterministic lexical baseline
        └── W+G: lexical retrieval + grammar cards + LLM generation
                                      ↓
                         structural validation and comparison
```

The current work is a synthetic-data prototype, not a complete end-to-end machine-translation benchmark or a claim of paper-equivalent results. The concrete experiment boundary is recorded in [docs/project_charter.md](docs/project_charter.md), and every later decision belongs in [docs/decision_log.md](docs/decision_log.md).

## Repository map

| Area | Responsibility |
|---|---|
| `docs/` | project decisions, architecture, schemas, daily and experiment records |
| `configs/` | versioned W-only and W+G run settings |
| `inputs/` | frozen controlled English input sets |
| `resources/` | normalized working lexicon and grammar-card structures |
| `src/warlpiri_synth/` | deterministic baseline, retrieval, prompting, providers, validation, evaluation |
| `scripts/` | thin repeatable command entry points |
| `tests/` | focused tests for deterministic and schema-level behaviour |
| `results/<run_id>/` | one self-contained run's outputs, metadata, summary and cases |
| `reference/` | MTOB method notes and legacy-demo comparison notes |
| `report/` | report materials, created only after experimental evidence exists |

## Working status

The deterministic W-only baseline and W+G pipeline each have saved,
auditable `v1` runs on `chore/bootstrap`. Their provider-free structural
comparison materials are saved; the project stops here pending a report-phase
decision. See [STATE.md](STATE.md) for the evidence boundary.

## Local configuration

Copy `.env.example` to a local `.env` only when an approved provider run is needed. `.env` is ignored by Git. Never put a real key in an issue, commit, document, command output, or pull request.

## Reference entry points

- [MTOB official repository](https://github.com/lukemelas/mtob)
- [MTOB paper](https://arxiv.org/abs/2309.16575)
- [Project links and local reference layout](docs/reference_links.md)
