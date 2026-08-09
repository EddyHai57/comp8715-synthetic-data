# Configurations

This directory will hold immutable, versioned run configurations:

- `w_only_v1.yaml`: input version, lexical baseline options and output naming.
- `w_plus_g_v1.yaml`: retrieval limits, prompt version, provider/model settings, temperature, timeout and output naming.

Configuration files contain no provider key. A changed configuration creates a new config version rather than overwriting a run's historical configuration.

`w_only_v1.yaml` and `w_only_v1_002.yaml` are retained W-only configurations.
The latter owns the auditable baseline run; its distinct run ID and output
directory prevent replacement of the earlier immutable directory.

`w_plus_g_v1.yaml` fixes the DeepSeek model, base URL, temperature, timeout,
resource paths and separate dry-run/real-run directories. It contains no key.
`w_plus_g_smoke_v1.yaml` owns the separate one-input provider smoke directory;
invoke it with `--execute-provider --max-inputs 1` only after explicit approval.

`comparison_w_only_wg_v1.yaml` names the immutable, provider-free comparison
of the audited W-only and future full W+G result directories.
