# Configurations

This directory will hold immutable, versioned run configurations:

- `w_only_v1.yaml`: input version, lexical baseline options and output naming.
- `w_plus_g_v1.yaml`: retrieval limits, prompt version, provider/model settings, temperature, timeout and output naming.

Configuration files contain no provider key. A changed configuration creates a new config version rather than overwriting a run's historical configuration.
