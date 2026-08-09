# V2 Team-Provided Working Lexicon Inventory

## Status and boundary

This is a local, uncommitted **team-provided working lexicon**. It is not an
official dictionary, an externally verified linguistic resource, or a
redistributable dataset. Its licence status is **unconfirmed**.

The source checkout is the clean local `references/lexc-draft-plan` repository
on `lexc-minimal`, whose current local commit is
`98976b2f06631d43969f0d6c956bbb860ead90dc`. The available TSV was introduced
in its local history by `d8c145238703f0570ff99b1aa7b10cdc96132848`
(`minimal setup`). This records local traceability only; it does not establish
that the TSV is the missing historical JSONL resource or that its upstream
source is licensed for redistribution.

## Immutable local artifacts

| Artifact | Local path | Records | SHA-256 |
|---|---|---:|---|
| Exact TSV snapshot | `resources/v2_team_lexicon/lexc_en_wbp_v2.tsv` | 1,557 | `6f0e07c147960e10ff31d5e2d884bd3f4e6f528836871fb90ae509d94c069482` |
| Normalized lexical contract | `resources/v2_team_lexicon/lexicon_v2_team.jsonl` | 1,557 | `5d65f6305688335c6284524bef1643cfc62970d872b23ee139b6b4fc6f5cd654` |
| Machine-readable manifest | `resources/v2_team_lexicon/resource_manifest_v2_team.json` | — | immutable alongside the two artifacts |

The snapshot was copied from the local source path recorded in the manifest:
`references/lexc-draft-plan/LexC-Gen/lexicons/en_wbp.tsv`. The original source
file and all `references/lexc-draft-plan/LexC-Gen/out/real_run/` artifacts were
not modified.

## Field mapping

| TSV input | V2 JSONL fields | Rule |
|---|---|---|
| First tab-separated field | `english_glosses[0]`, `source_gloss`, `source_english` | Exact source field is retained; trimmed value is used for retrieval. |
| Second tab-separated field | `lemma`, `source_warlpiri` | Exact source field is retained; trimmed value is used as the Warlpiri form. |
| Non-blank physical line number | `source_line_number`, `source_entry_id` | Stable ID is `lexc-en-wbp-line-<six digits>`. |
| Non-blank record order | `entry_id` | Stable ID is `lex-v2-team-<six digits>`. |
| Unavailable source metadata | `pos`, `source_examples`, `source_confidence` | Fixed as `unknown`, empty string and `not-provided`; no POS or examples are invented. |

The builder rejects malformed rows and refuses to replace an existing v2 file
with different bytes. The normalized record retains source fields so a chosen
project entry can be traced to the snapshot line.

## Licence and reporting language

No licence file or resource-level licence was found in the team checkout. Local
planning material points to AusIL/ICIP and says permission is required before
public redistribution. All report-facing text must therefore say
**team-provided working lexicon** and retain the licence limitation.
