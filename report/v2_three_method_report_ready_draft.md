# Report-Ready Draft: Three-Method Warlpiri Prototype Comparison

## Research question and scope

This prototype asks a narrow, auditable question: on the same frozen set of 16
controlled English inputs and the same versioned working lexicon, what
saved-record evidence distinguishes a deterministic W-only lexical baseline
from a W+G pipeline that retrieves grammar-card context before generation? A
secondary question is how a LexC word-level dictionary baseline can be
positioned without treating it as a language-quality-equivalent system.

The study is an MTOB-inspired synthetic-data prototype, not an end-to-end
machine-translation benchmark. Its evidence supports resource identity,
structural traceability, failure accounting and reproducibility. It does not
measure BLEU, chrF, translation accuracy, full MTOB reproduction, or linguistic
correctness. Accordingly, it makes no W+G superiority claim.

## Resources and controlled design

All three methods use the frozen v2-team input set of 16 English sentences with
SHA-256 5e3db20a067065656f70b91c41427636620a0d3792f424dcdd945fd9b88ccad4
and the same normalized 1,557-record lexicon with SHA-256
5d65f6305688335c6284524bef1643cfc62970d872b23ee139b6b4fc6f5cd654. The
TSV snapshot retained for the LexC baseline has SHA-256
6f0e07c147960e10ff31d5e2d884bd3f4e6f528836871fb90ae509d94c069482.

This resource is described only as a team-provided working lexicon. The
historically configured JSONL is missing, no resource-level licence was found,
and local repository history does not prove that the TSV is the historical run
resource. The experiment therefore keeps the snapshot local and makes neither
an official-dictionary nor redistribution claim.

The controlled bundle records 10 working grammar cards with SHA-256
ac3c9ff3d564a0ad8ddcd02e39b43ec2bd4e0b31ced2d5c5b60a8541fdf2769f. The
grammar-card hash is shared in all run metadata to identify the common bundle,
but cards are actually used only by W+G. This is deliberate: selected
grammar-card context is the treatment in the W-only versus W+G ablation.

## Methods

W-only is the project’s deterministic lexical-substitution baseline. It writes
selected dictionary IDs and any English source tokens that cannot be mapped, so
passthrough behaviour is observable rather than hidden.

W+G first retrieves lexical candidates, selects working grammar cards, and then
uses the configured DeepSeek deepseek-v4-flash pipeline at temperature 0.0. Each
saved row includes candidate dictionary IDs, used IDs, selected grammar-card
IDs, parse status and, when applicable, a safe error type. A failed provider
response is preserved as a record rather than discarding its input.

LexC word is a secondary controlled dictionary-style baseline. It calls the
team checkout’s TSV loader and token-selection routine with seed 0 and a
passthrough fallback, but writes only project-owned v2 output. It shares the
frozen v2 input and normalized lexicon hashes, has no provider call, and does
not use grammar cards. It is useful for observing dictionary-selection and
passthrough behaviour, but not for direct W+G quality comparison. It also does
not reproduce the teammate repository’s historical 67-output run because that
run used different inputs and the original JSONL is unavailable.

## Results

The saved three-method comparison finds exact 16-way input alignment: W-only,
W+G and LexC each contain 16 unique input IDs and carry the same input,
normalized-lexicon and grammar-card metadata hashes. The W+G validator returns
valid: true. It finds no missing or duplicate input IDs, no unknown
dictionary/card IDs, no used ID outside a candidate set, no invalid
provider-error preservation, and no persisted request or credential fields.

The two provider-free methods both emit 16 non-empty rows. W-only records at
least one unmapped source token in every row, with 53 unmapped tokens in total.
LexC also records unmapped source tokens in every row, with 55 in total, and
records 22 selected token translations under its fixed-seed configuration.
These values describe stored lexical-substitution behaviour; they are not error
rates or language-quality measures.

W+G retains all 16 inputs. Fourteen rows have parse status ok, non-empty output,
selected grammar-card IDs, and used dictionary IDs contained in their retrieved
candidate IDs. Two rows are preserved as provider errors: enw-v1-014 records
invalid structured content, and enw-v1-015 records a transport error. Their
candidate and selected-card context remain saved, while their output text and
used IDs are deliberately empty. The analysis does not convert those failures
into successful outputs.

For enw-v1-001, The man saw the dog, W-only and LexC select different saved
dictionary IDs and both retain the same unmapped English tokens, whereas the
W+G record has a saved candidate-to-used-ID subset relation and five selected
card IDs. For enw-v1-002, The woman found food, the three saved outputs again
use different lexical traces, and W+G records its candidate, used-ID and card
chain. These examples show structural differences and traceability only; they
do not assess the correctness of any Warlpiri string.

## Interpretation

The primary ablation is W-only versus W+G because both consume the same frozen
input and normalized lexicon, while W+G additionally receives selected
grammar-card context. The saved material supports an operational comparison:
W-only makes passthrough limitations visible, while 14 successful W+G rows
record an inspectable candidate, used-entry and selected-card trail. That is a
claim about auditability of stored records, not an outcome-quality comparison.

LexC is discussed separately. It is controlled with respect to the v2
input/resource bundle and fixed operational settings, but follows a token-level
seeded selection routine and has no grammar-card conditioning. Its different
substitution choices and unmapped-token accounting are evidence about
dictionary-style behaviour, not proof that it outperforms or underperforms
W-only or W+G linguistically.

## Limitations, licence status and ethics

The 16 controlled inputs are too small for generalisation. Two W+G provider
errors mean the saved run contains 14 successful structured outputs, not 16.
The grammar cards remain working resources: they contain no per-card citation,
page or excerpt that would support an external linguistic-validation claim. Run
metadata records a dirty working tree, so reproducibility should rely on saved
config, explicit hashes, output pins and validator evidence rather than an
assertion that the code tree was clean.

The key ethical and legal limitation is lexical provenance. The TSV snapshot has
local source traceability but an unconfirmed licence. It must stay described as
a team-provided working lexicon, must not be presented as an official dictionary,
and must not be publicly redistributed in full. The report therefore presents
hashes, counts, method behaviour and a few saved examples, not a copied
dictionary.

## Reproducibility appendix

The evidence chain is held in three run metadata files, the W+G validator, the
existing W-only/W+G comparison summary and cases, and the saved-only
three-method artifacts:

    configs/three_method_comparison_v2_team_20260810_001.yaml
    results/three-method-comparison-v2-team-20260810-001/three_method_summary.json
    results/three-method-comparison-v2-team-20260810-001/three_method_records.jsonl
    results/three-method-comparison-v2-team-20260810-001/three_method_cases.jsonl

The three-method summary is pinned by SHA-256
ba27deacd9d68ca52409f0177a8dd20f2f08b53fb6860bdd166780fbccb0bbfc. The
all-record and case artifacts are pinned by SHA-256
fee9df3ea9c07fac169a1f9b3612c7d3260d13ca2fadc40fd2067ef736408639 and
fdc99aead6889e74894e11c5661f817024e030cc4c8ad5f979af16eb2ced395.

The generation-free validation command is:

    python scripts\validate_wg_run.py --run-dir results\wg-v2-team-20260810-001 --inputs inputs\v2_team_lexicon\controlled_english_v2_team.jsonl --lexicon resources\v2_team_lexicon\lexicon_v2_team.jsonl --cards resources\grammar_cards_v1.jsonl

For a fresh comparison, copy the three-method config, assign a new comparison ID
and output directory, and run scripts\build_three_method_comparison.py. The
script rejects output-directory replacement by design.

## Sprint Grade Case use

The COMP8715 Sprint Grade Case template is not a research-paper template. It
requires a team self-assessment, direct rubric justification, responses to
feedback, and all relevant evidence in the document itself; it does not review
external links and permits at most 10 pages excluding the cover. This draft can
be condensed into the Execution and Quality section and appendix. It does not
supply evidence for a grade band, stakeholder engagement, planning or
reflection, so those claims should be written only from separate team records.
