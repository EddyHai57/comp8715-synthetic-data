# Results Layout

Each real run will create `results/<run_id>/` with:

```text
baseline_outputs.jsonl or wg_outputs.jsonl
run_metadata.json
summary.json
cases.md
```

The comparison evaluator reads these saved files. It does not regenerate outputs or silently replace a historical run.
