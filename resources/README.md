# Working Resources

This directory contains the immutable `lexicon_v1.jsonl` and
`grammar_cards_v1.jsonl` working resources used by the pipeline. Their
record fields are defined in `docs/data_contract.md`; their exact SHA-256
values and source boundary are recorded in `resource_manifest_v1.json` and
`docs/resource_inventory.md`.

Each pipeline run records the hash of the exact lexicon and grammar-card files it consumed. The W-only baseline receives lexical records only; W+G additionally receives selected grammar cards.
