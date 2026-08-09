# Project Charter

## Problem

The team is studying how MTOB-style conditioning resources affect synthetic-data generation for a low-resource-language setting. The first milestone asks a narrowly testable question:

> On the same frozen controlled English inputs, does adding selected grammar cards to lexical retrieval produce outputs with better traceability and fewer detectable structural issues than a lexical W-only baseline?

## First milestone scope

| Included | Excluded for this milestone |
|---|---|
| English-to-Warlpiri controlled inputs | an end-to-end MT benchmark |
| W-only deterministic lexical baseline | S examples and a gold T test split |
| W+G provider generation | BLEU, chrF and translation-accuracy claims |
| 10–20 frozen inputs | training or fine-tuning a model |
| run metadata, structural checks and cases | paper-equivalent MTOB number reproduction |

## Deliverables before report writing

1. Versioned input, lexicon and grammar-card structures with stable IDs.
2. A reproducible W-only run and a W+G run over the same input version.
3. A comparison summary that can be regenerated from `results/<run_id>/`.
4. Three improvement cases and two failure cases with input IDs and evidence.
5. Decision, issue, daily and experiment logs sufficient for another teammate to retrace the result.

## Parallel tracks

- **MTOB method track:** read/clone the official implementation, run its debug path when locally available, and capture method notes in `reference/mtob_notes.md`.
- **Warlpiri prototype track:** build the W-only and W+G pipeline in this repository. It is the current teacher-facing implementation track.

The tracks exchange method understanding, not source code or run outputs.
