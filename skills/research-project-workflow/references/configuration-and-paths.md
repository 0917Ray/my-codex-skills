# Configuration and paths

Prefer versioned `.yaml` files for new experiment and plotting configs. Use safe YAML loading and validate the parsed structure. Preserve another format when required by an existing consumer or established tooling; for example, a plotting tool that only accepts JSON should keep a JSON interface. This preference concerns configuration, not result formats or label-mapping metadata. For workflows that exist, give standard, quick, and sweep runs distinct named configs while sharing implementation.

Declare relevant inputs and protocol metadata, method/model choices, experimental variables, seeds, sample limits, resource settings, output location, variant identity, and optional post-processing. Keep presentation choices separate from data collection: recording more metrics than a figure displays should not require rerunning the experiment to change the figure.

Define and document precedence, usually `defaults < config < explicit CLI overrides`. Distinguish an omitted CLI option from an explicit false/zero value so parser defaults do not accidentally override config values. Validate unknown keys, types, ranges, duplicate experiment combinations, conflicting options, required files, and path-component identifiers before expensive computation. Avoid mutating the source config during temporary overrides.

Resolve project-config relative paths against one documented base, normally the repository root, including relative config paths supplied through CLI if that is the chosen convention. For a script directly in `scripts/`, this may be:

```python
PROJECT_ROOT = Path(__file__).resolve().parents[1]
```

This depth is specific to that layout. After moving code into a package, use an explicit project-root/config mechanism or a valid installed-resource strategy rather than blindly copying `parents[1]`. Honor absolute external data/checkpoint paths when supplied. A standalone plot bundle uses its config directory as the relative-path base.

Log the resolved settings after all overrides, the command, device/task assignment, and relevant software/code version when available. For an uncommitted tree, a commit alone does not fully identify the executed code; record its dirty state or a suitable snapshot rather than implying otherwise. Do not serialize secrets from environment variables into provenance records.

## Verify changed configuration

Check that invalid/unknown fields fail before expensive work, explicit CLI overrides win without rewriting the baseline config, and paths work from the documented base even when the shell starts elsewhere.
