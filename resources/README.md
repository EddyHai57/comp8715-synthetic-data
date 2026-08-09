# Working Resources

This directory will contain the normalized `lexicon.jsonl` and `grammar_cards.jsonl` structures used by the pipeline. Their record fields are defined in `docs/data_contract.md`.

Each pipeline run records the hash of the exact lexicon and grammar-card files it consumed. The W-only baseline receives lexical records only; W+G additionally receives selected grammar cards.
