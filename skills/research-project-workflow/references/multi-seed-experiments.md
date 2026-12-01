# Sequential multi-seed experiments

When writing stochastic training/evaluation scripts, support one experiment invocation with an ordered seed list in YAML. For example, adapt these illustrative keys to the project's implemented interface:

```yaml
seeds: [11, 42, 123]
output_dir: runs/method_sweep
```

Validate a nonempty list of distinct integer seeds within the active libraries' supported range, rejecting booleans and duplicates. Execute seeds sequentially in the configured order within each parameter combination by default; independent combinations can run concurrently as described in [gpu-scheduling.md](gpu-scheduling.md). Do not require users to edit the config or run a shell command separately for every seed. If existing tooling also accepts a single `seed`, define its precedence or reject conflicting `seed`/`seeds` inputs explicitly.

Before each seed, reset the random generators used by the project (e.g. Python, NumPy, framework CPU/GPU RNGs, sampler/DataLoader workers) and recreate mutable experiment state such as model initialization, optimizer, scheduler, scaler, and metric accumulators. Fresh processes per seed or a correctly isolated in-process loop are both valid. An explicitly requested continuation protocol is different from independent seed repeats. Record determinism settings and known nondeterministic operations rather than promising identical results on every device.

For each seed, run its required experiment tasks, record its actual seed and protocol, and persist completed records under `seed_<seed>/metrics/` before advancing to the next seed. Export `results.json`, `results.csv`, and `results.md` from the same records. Log the current seed and its position, such as `[INFO] Seed 42 (2/3)`, and keep runtime/failure context attributable to that seed in its `logs/`.

After the required seeds finish, collect their saved results and group by every non-seed comparison dimension, such as method, model, dataset/split, hyperparameter setting, and metric. Compute cross-seed statistics only within comparable groups; never average different sweep settings or treat batches/samples as independent seeds. Include per-seed values and seed identities, expected/completed seed counts, mean, explicitly defined standard deviation, metric units, and relevant sample counts. For sample standard deviation (`ddof=1`), a single completed seed has undefined uncertainty; encode it as null/blank and explain it in Markdown rather than inventing zero.

Within each combination, write the collected individual records as `summary/metrics/results.{json,csv,md}` and aggregated statistics as `summary/metrics/average_results.{json,csv,md}`. With one combination and no task layer, this summary sits directly under the execution. For multiple combinations, the execution-level `summary/metrics/` collects a comparison table retaining each combination's identity and statistics; it must not average different combinations together. The brace notation denotes three separate files for each basename. Generate all formats from one canonical record/statistics collection; additional formats are welcome when useful. Keep machine-readable values unrounded and format human-readable tables for inspection.

Keep completed outputs if a seed fails. State whether the runner stops or continues, list failed/missing seeds, and never label a partial collection as a complete experiment. A deliberately produced partial summary must disclose its actual seed count for each group and remain distinguishable from the final summary. An optional aggregation-only command may rebuild summaries from compatible saved seed records without retraining; it must not silently include unrelated executions.

## Verify implemented runners

Use a bounded fixture to check seed order, independent initialization, separate incremental outputs, and matching JSON/CSV/Markdown records. Check known statistics for separate parameter groups, a missing/failed seed, and single-seed uncertainty. These checks apply when the runner is implemented; the illustrative YAML does not execute an experiment.
