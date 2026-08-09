# Decision Log

| ID | Date | Decision | Rationale | Consequence |
|---|---|---|---|---|
| D-001 | 2026-08-09 | Create `EddyHai57/comp8715-synthetic-data` as the canonical long-lived public repository. | The legacy repository remains a useful reference but has different history and branch structure. | New work is developed here only. |
| D-002 | 2026-08-09 | First milestone is English-to-Warlpiri W-only versus W+G on 10–20 controlled inputs. | A small shared input set enables direct and auditable comparison. | No MT benchmark score is reported in this phase. |
| D-003 | 2026-08-09 | Keep MTOB debug and Warlpiri implementation as parallel tracks. | Method validation should inform but not block the prototype. | MTOB notes live under `reference/`; pipeline work lives under `src/`. |
| D-004 | 2026-08-09 | Use `chore/bootstrap` first, then two feature branches. | Shared schemas must stabilise before two contributors work in parallel. | Branch boundaries are defined in `AGENTS.md`. |
