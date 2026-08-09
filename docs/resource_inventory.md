# Working Resource Inventory

## Status and boundary

This inventory records the first project's **working** resources. It makes no
claim that the resources are externally verified, complete, licensed for a
larger release, or sufficient for linguistic evaluation.

## Version v1

| Resource | Canonical file | Records | SHA-256 | Source resource ID |
|---|---|---:|---|---|
| Working lexicon | `resources/lexicon_v1.jsonl` | 46 | `6e7ca417e611edbb4be1dc4f1e90864a84bec77c6412500f2b35d050ab00b562` | `legacy-warlpiri-lexicon-v1` |
| Working grammar cards | `resources/grammar_cards_v1.jsonl` | 10 | `ac3c9ff3d564a0ad8ddcd02e39b43ec2bd4e0b31ced2d5c5b60a8541fdf2769f` | `legacy-warlpiri-grammar-cards-v1` |

`resources/resource_manifest_v1.json` is the machine-readable source of the
same counts and hashes. A pipeline run records the hashes from that manifest,
not a descriptive label alone.

## Normalization trace

- The lexicon originated as a local candidate CSV. Each output record retains
  its source ID, original English gloss, examples and confidence field.
- Slash-separated gloss alternatives and explicit tense/person labels are
  retained as deterministic aliases for retrieval; the original gloss is never
  discarded.
- The grammar-card records retain their source IDs and limitations. All ten
  cards have `status: "working"`.
- `scripts/build_resources.py` regenerates the versioned files from candidate
  sources and refuses to overwrite a frozen version with different content.

## Known limitation

The inherited grammar-card file attributes its content to Nash ANU resources
but lacks card-level citations. Treat card checks as project-specific,
simplified structural checks until that provenance is independently audited.
