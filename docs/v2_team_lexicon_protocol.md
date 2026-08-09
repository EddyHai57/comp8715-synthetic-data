# V2 Team Lexicon Controlled-Run Protocol

## Shared resources and inputs

The controlled v2 runs use the following fixed bundle:

- Input: `inputs/v2_team_lexicon/controlled_english_v2_team.jsonl`, 16 records,
  SHA-256 `5e3db20a067065656f70b91c41427636620a0d3792f424dcdd945fd9b88ccad4`.
- Lexicon: `resources/v2_team_lexicon/lexicon_v2_team.jsonl`, 1,557 records,
  SHA-256 `5d65f6305688335c6284524bef1643cfc62970d872b23ee139b6b4fc6f5cd654`.
- Grammar cards: `resources/grammar_cards_v1.jsonl`, 10 working cards,
  SHA-256 `ac3c9ff3d564a0ad8ddcd02e39b43ec2bd4e0b31ced2d5c5b60a8541fdf2769f`.

The v2 input file retains every `input_id`, English sentence and candidate card
list from the frozen v1 set. It adds `source_required_glosses` to retain the v1
lexical intent and replaces `required_glosses` only with exact, non-function-word
TSV phrase matches occurring in the same English sentence. The binding is a new
input version, not an edit to the v1 freeze. The coverage checker reports
`16/16 inputs covered` for this v2 bundle.

## Saved local artifacts

| Role | Config | Output | Provider |
|---|---|---|---|
| W-only | `configs/w_only_v2_team_20260810_001.yaml` | `results/w-only-v2-team-20260810-001/` | none |
| LexC word baseline | `configs/lexc_word_v2_team_20260810_001.yaml` | `results/lexc-word-v2-team-20260810-001/` | none |
| W+G retrieval/prompt plan | `configs/w_plus_g_v2_team_20260810_001.yaml` | `results/wg-v2-team-20260810-001-dry-run/` | not called |
| W+G generated output | `configs/w_plus_g_v2_team_20260810_001.yaml` | `results/wg-v2-team-20260810-001/` | DeepSeek / `deepseek-v4-flash` |
| W-only vs W+G structural comparison | `configs/comparison_w_only_wg_v2_team_20260810_001.yaml` | `results/comparison-w-only-vs-wg-v2-team-20260810-001/` | none |

The LexC baseline imports the teammate checkout's existing TSV loader, tokenizer
and seeded candidate-selection routine at run time. It consumes the local TSV
snapshot and writes project-owned outputs only. Its metadata records the same
input, normalized lexicon and grammar-card hashes as W-only, plus the TSV
snapshot hash. It is an additional dictionary-style baseline, not a W+G result.

## Saved-output integrity pins

The following SHA-256 values identify the saved v2 outputs at Gate 5 close:

- W-only `baseline_outputs.jsonl`:
  `95b02d98343814edef4df047291bc14e16a780862575506d31014357c43e5d0d`.
- LexC `lexc_outputs.jsonl`:
  `1ae6f7f3f92bed97d4efd20c3f09bb9cc2c5ee656df4b9654a608b19528878a8`.
- W+G `wg_outputs.jsonl`:
  `3135c714572ba1326b307066dfd1b3e143bb211ec39896135c4b2a7f584b80cc`.
- Comparison `comparison_summary.json`:
  `c8b6a3b0b73888c6f8675e1e7eb12de2c3c1ac6c9d6d51e80a869c41643f0252`.
- Comparison `comparison_cases.jsonl`:
  `0ecba9a6832577f233fac1dbf0653589689c973d26eb0725037144a4a9aabe9c`.

## Comparison boundary

W-only and a full W+G run are directly comparable only when their
saved metadata has exact equality for `input_version`, `input_hash`,
`lexicon_hash` and `grammar_cards_hash`. The saved comparison command enforces
those conditions and creates no provider call.

After explicit user approval for the provider call and process-local `.env`
loading, the 16-input W+G run was saved without displaying, storing, or
committing the credential. `validate_wg_run.py` reports valid structural and
resource-trace alignment: all 16 input IDs are present exactly once, 14 records
have `parse_status: ok`, and two records retain `parse_status: provider_error`.
Those two records are valid failure-preservation evidence, not generated-output
evidence. The comparator therefore reports exact 16-input/resource alignment,
14 non-empty and traceable W+G outputs, and two preserved provider-error rows.
It also saves three W+G structural-trace cases and two W-only unmapped-token
limitation cases. These are not language-quality measures.

LexC is not a direct quality-comparison arm: it uses the same frozen input and
traceable lexicon bundle, but applies token-level seeded dictionary substitution
and no grammar-card conditioning. It may be compared for saved input/resource
identity and trace structure only; do not infer translation quality or report
BLEU, chrF, translation accuracy, or a complete MTOB reproduction.

## Safe report wording

> We evaluated resource-trace artifacts on 16 controlled English inputs using a
> team-provided working lexicon with unconfirmed licence status. W-only and W+G
> share the same versioned input and resource hashes; the saved W+G run contains
> 14 structurally parsed outputs and two preserved provider-error records. The
> LexC word baseline is reported separately because its token-substitution
> mechanism and absence of grammar-card conditioning make it an additional
> dictionary-style reference, not a quality-equivalent arm. We make no language
> quality, BLEU, chrF, translation-accuracy, or complete-MTOB-reproduction
> claim from these materials.
