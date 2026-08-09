# V2 Three-Method Controlled Comparison Materials

## Status and evidence boundary

This document is derived only from saved v2 artifacts. It does not re-run a
model, call an API, alter frozen results, or reproduce the full dictionary. The
primary comparison is W-only versus W+G. LexC word output is a controlled,
secondary dictionary-style baseline, not a language-quality-equivalent arm and
not a reproduction of historical teammate output.

The resource is a team-provided working lexicon, not an official dictionary.
Its licence is unconfirmed. The material records structural and resource-trace
facts only; it makes no linguistic-correctness, translation-superiority, or
translation-quality-metric claim.

## Frozen resources and controlled design

| Item | Fixed artifact and evidence | Boundary |
|---|---|---|
| Inputs | 16 frozen v2-team English inputs; SHA-256 5e3db20a067065656f70b91c41427636620a0d3792f424dcdd945fd9b88ccad4 | All three methods use exactly these inputs. |
| Working lexicon | 1,557-record normalized JSONL, SHA-256 5d65f6305688335c6284524bef1643cfc62970d872b23ee139b6b4fc6f5cd654; TSV snapshot, SHA-256 6f0e07c147960e10ff31d5e2d884bd3f4e6f528836871fb90ae509d94c069482 | Local team-provided working lexicon only; no official-source or redistribution claim. |
| Grammar cards | 10 working cards; SHA-256 ac3c9ff3d564a0ad8ddcd02e39b43ec2bd4e0b31ced2d5c5b60a8541fdf2769f | Only W+G actually uses cards. They are not externally verified linguistic evidence. |
| Saved analysis | results/three-method-comparison-v2-team-20260810-001/ | This is analysis of saved records, not a new experiment. |

The three-method summary records exact 16-way input alignment. Its embedded W+G
validator reports no missing, unexpected, duplicate, or unknown resource IDs;
no used IDs outside candidates; no provider-error preservation violation; and
no forbidden persisted request or credential field.

## Method and resource-trace table

| Method | Role | Mechanism | Actual provider / grammar-card use | Saved trace | Structural accounting |
|---|---|---|---|---|---|
| W-only | Primary ablation baseline | Project deterministic lexical substitution with passthrough for unmapped source tokens | No provider; no card use | Output text, used entry IDs, unmapped tokens | 16 non-empty records; 53 unmapped tokens across all 16 records. |
| W+G | Primary ablation treatment | Lexical retrieval, selected grammar-card context, then DeepSeek structured generation | DeepSeek deepseek-v4-flash at temperature 0.0; cards used on all 16 saved records | Candidate IDs, used IDs, selected card IDs, parse status, safe error type | 14 ok and non-empty/traceable records; 2 provider_error records; all 16 retain candidate/card context. |
| LexC word | Secondary dictionary-style baseline | Team LexC TSV loader, seed 0, token-level selection, passthrough fallback | No provider; no card use | Output text, used IDs, unmapped tokens, translated-token count | 16 non-empty records; 22 selected token translations; 55 unmapped tokens across all 16 records. |

LexC source_snapshot_hash equals the frozen TSV snapshot hash. It shares the
v2 input, normalized lexicon and grammar-card metadata hashes with W-only and
W+G. The shared grammar-card hash identifies the controlled bundle, not
actual grammar-card use: that use is the W+G treatment.

## Claim - evidence - limitation matrix

| Permitted claim | Saved evidence | Limitation |
|---|---|---|
| All three methods share the 16 frozen inputs and normalized v2 lexicon. | three_method_summary.json exact alignment and matching hashes; three run_metadata.json files. | This controls stored resources, not external linguistic validity. |
| W-only exposes unmatched lexical material. | W-only metadata and three_method_summary.json: 53 unmapped tokens. | This is a trace count, not an error rate or quality score. |
| Fourteen W+G records retain candidate-to-used-ID and selected-card traces. | Embedded wg_validator_summary, three_method_records.jsonl and W+G metadata. | Traceability does not prove grammatical or semantic correctness. |
| Two W+G failures were retained. | three_method_records.jsonl and cases for enw-v1-014 and enw-v1-015. | The run is not 16 successful generations. |
| LexC is a fixed-seed dictionary-style reference. | LexC metadata and three_method_summary.json. | It has no card conditioning and is not a quality-equivalent W+G arm or a historical-output reproduction. |
| The lexicon has local traceability but licence limits. | docs/resource_inventory_v2_team.md; docs/issue_log.md I-005; source-snapshot hash. | It cannot be called official or publicly redistributed. |

## Same-input trace cases

The cases below come from three_method_cases.jsonl. They show saved output and
trace differences only; they do not decide which string is linguistically
correct.

### enw-v1-001 - The man saw the dog.

| Method | Saved output | Trace observation |
|---|---|---|
| W-only | the wati saw the jarntu | Used lex-v2-team-001266 and lex-v2-team-000075; passed through the, saw, the. |
| LexC word | the yardi-parnta saw the punpulu | Seeded TSV selection used lex-v2-team-001418 and lex-v2-team-001007; the same three tokens passed through. |
| W+G | wati-rlu jarntu nyangu | Status ok; used IDs are a subset of four candidate IDs; five selected card IDs are recorded. |

### enw-v1-002 - The woman found food.

| Method | Saved output | Trace observation |
|---|---|---|
| W-only | the karrparnu-parnta found jirnarri | Two dictionary IDs; passed through the and found. |
| LexC word | the karrparnu-parnta found wirrpirninjakarra | Seeded TSV selection records two IDs; passed through the and found. |
| W+G | rduju-rlu jirnarri wantija | Status ok; two used IDs are contained in four candidate IDs; five selected card IDs are recorded. |

The cases show different saved lexical selections and trace fields. They are not
examples of a judged translation improvement.

## W+G provider-error accounting

All W+G rows remain in three_method_records.jsonl. The two failures are listed
separately so a report cannot silently count them as outputs.

| Input ID | English input | Status | Safe error type | Preserved context |
|---|---|---|---|---|
| enw-v1-014 | The dog ran. | provider_error | invalid_structured_content | Two candidate IDs and four selected-card IDs remain; output text and used IDs are empty. |
| enw-v1-015 | The child dug. | provider_error | transport_error | One candidate ID and three selected-card IDs remain; output text and used IDs are empty. |

## Licence, ethics and evidence limits

- The configured historical scraper/output/warlpiri_lexicon.jsonl is absent;
  the available TSV is not evidenced as that historical resource.
- No resource-level licence file was found. The TSV stays local, is called only
  a team-provided working lexicon, and is not reproduced in full here.
- Grammar cards have working status and lack per-card citations, pages or
  excerpts. They support conditioning, not external linguistic validation.
- Sixteen controlled inputs support a small audit trail, not generalisation.
- No BLEU, chrF, translation accuracy, complete MTOB reproduction, or
  superiority conclusion is available from these materials.

## Reproducibility and integrity pins

| Artifact | SHA-256 |
|---|---|
| three_method_summary.json | ba27deacd9d68ca52409f0177a8dd20f2f08b53fb6860bdd166780fbccb0bbfc |
| three_method_records.jsonl | fee9df3ea9c07fac169a1f9b3612c7d3260d13ca2fadc40fd2067ef736408639 |
| three_method_cases.jsonl | fdc99aead6889e74894e11c5661f817024e030cc4c8ad5f979af16eb2ced395 |

Read-only validator command:

    python scripts\validate_wg_run.py --run-dir results\wg-v2-team-20260810-001 --inputs inputs\v2_team_lexicon\controlled_english_v2_team.jsonl --lexicon resources\v2_team_lexicon\lexicon_v2_team.jsonl --cards resources\grammar_cards_v1.jsonl

For an independent three-method recomputation, copy the saved comparison config
to a new file and change only comparison_id and output_dir. The CLI refuses to
replace an existing comparison directory.

## Sprint Grade Case embedding note

The Sprint Grade Case rubric requires all evidence in the submitted document,
does not review external links, and caps the body plus appendix at 10 pages.
These materials can supply concise evidence for Execution and Quality and an
appendix. They do not justify a grade band, stakeholder-engagement claim,
planning claim, tutor-feedback response, or team reflection; those require
separately documented team evidence.
