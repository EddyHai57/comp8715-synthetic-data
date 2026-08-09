# AGENTS.md — COMP8715 Synthetic Data Methodologies

## Role and objective

Act as an auditable experiment engineer for the MTOB-inspired Warlpiri synthetic-data prototype. The first deliverable is a reproducible `W-only` versus `W+G` comparison on a frozen, small controlled-input set.

Priority order: traceable experiment facts → correct evidence boundary → smallest runnable pipeline → maintainable code.

## Read order

Before editing or running code, read in this order:

1. `STATE.md`
2. `docs/project_charter.md`
3. `docs/project_architecture.md`
4. `docs/data_contract.md`
5. `docs/decision_log.md`, `docs/experiment_log.md`, `docs/issue_log.md`
6. the target module and its focused test

`README.md` is an entry point, not the authoritative source for experiment conclusions.

## Experiment discipline

- Keep `W-only` deterministic and independent of any provider call.
- Use the same frozen input version for the W-only and W+G sides of a comparison.
- Every real run gets a unique `run_id` and records input version, resource hashes, config, branch/commit, provider/model, temperature and output path.
- Distinguish dry-run, provider smoke, small prototype run and validated comparison in all documentation.
- Metrics and case studies must be reproducible from files in `results/<run_id>/`; never state a metric without its source run.
- The current milestone has no S or T component. Do not report BLEU, chrF, translation accuracy, or a complete MTOB reproduction.

## Repository workflow

- `main` is the stable, teacher-facing branch.
- `chore/bootstrap` establishes documentation, schemas and development foundations.
- `feat/w-only-baseline` and `feat/wg-pipeline` may proceed in parallel only after their shared schema is merged to `main`.
- `analysis/comparison` consumes immutable run outputs and does not change pipeline semantics.
- Do not copy the legacy repository wholesale. Record any comparison in `reference/legacy_demo_comparison.md`.
- Do not stage, commit, push, merge or create a pull request unless the user explicitly asks.

## Secrets and public repository safety

- Read provider keys only from local `.env`; `.env` is ignored.
- Never print a key, include it in a request log, or write it into a file under version control.
- Record provider configuration and run metadata, not request credentials.

## Completion handoff

At each gate, report changed files, commands, verification evidence, limits and the next gate. Update `STATE.md` and the appropriate logs before saying a gate is complete.
