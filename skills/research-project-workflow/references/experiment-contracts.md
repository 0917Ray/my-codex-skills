# Configuration, execution, and artifact contracts

Read when implementing experiment configs, output writers, aggregation, or reproducible plotting. Apply the relevant contracts to the project's stack; these are not a request to introduce a new framework.

## Configuration and paths

Prefer versioned `.yaml` files for new experiment and plotting configs. Use safe YAML loading and validate the parsed structure. Preserve another format when required by an existing consumer or established tooling; for example, a plotting tool that only accepts JSON should keep a JSON interface. This preference concerns configuration, not result formats or label-mapping metadata. For workflows that exist, give standard, quick, and sweep runs distinct named configs while sharing implementation.

Declare relevant inputs and protocol metadata, method/model choices, experimental variables, seeds, sample limits, resource settings, output location, variant identity, and optional post-processing. Keep presentation choices separate from data collection: recording more metrics than a figure displays should not require rerunning the experiment to change the figure.

Define and document precedence, usually `defaults < config < explicit CLI overrides`. Distinguish an omitted CLI option from an explicit false/zero value so parser defaults do not accidentally override config values. Validate unknown keys, types, ranges, duplicate experiment combinations, conflicting options, required files, and path-component identifiers before expensive computation. Avoid mutating the source config during temporary overrides.

Resolve project-config relative paths against one documented base, normally the repository root, including relative config paths supplied through CLI if that is the chosen convention. For a script directly in `scripts/`, this may be:

```python
PROJECT_ROOT = Path(__file__).resolve().parents[1]
```

This depth is specific to that layout. After moving code into a package, use an explicit project-root/config mechanism or a valid installed-resource strategy rather than blindly copying `parents[1]`. Honor absolute external data/checkpoint paths when supplied. A standalone plot bundle uses its config directory as the relative-path base.

Log the resolved settings after all overrides, the command, device/task assignment, and relevant software/code version when available. For an uncommitted tree, a commit alone does not fully identify the executed code; record its dirty state or a suitable snapshot rather than implying otherwise. Do not serialize secrets from environment variables into provenance records.

## Sequential multi-seed experiments

When writing stochastic training/evaluation scripts, support one experiment invocation with an ordered seed list in YAML. For example, adapt these illustrative keys to the project's implemented interface:

```yaml
seeds: [11, 42, 123]
output_dir: runs/method_sweep
```

Validate a nonempty list of distinct integer seeds within the active libraries' supported range, rejecting booleans and duplicates. Execute seeds sequentially in the configured order within each parameter combination by default; independent combinations can run concurrently as described below. Do not require users to edit the config or run a shell command separately for every seed. If existing tooling also accepts a single `seed`, define its precedence or reject conflicting `seed`/`seeds` inputs explicitly.

Before each seed, reset the random generators used by the project (e.g. Python, NumPy, framework CPU/GPU RNGs, sampler/DataLoader workers) and recreate mutable experiment state such as model initialization, optimizer, scheduler, scaler, and metric accumulators. Fresh processes per seed or a correctly isolated in-process loop are both valid. An explicitly requested continuation protocol is different from independent seed repeats. Record determinism settings and known nondeterministic operations rather than promising identical results on every device.

For each seed, run its required experiment tasks, record its actual seed and protocol, and persist completed records under `seed_<seed>/metrics/` before advancing to the next seed. Export `results.json`, `results.csv`, and `results.md` from the same records. Log the current seed and its position, such as `[INFO] Seed 42 (2/3)`, and keep runtime/failure context attributable to that seed in its `logs/`.

After the required seeds finish, collect their saved results and group by every non-seed comparison dimension, such as method, model, dataset/split, hyperparameter setting, and metric. Compute cross-seed statistics only within comparable groups; never average different sweep settings or treat batches/samples as independent seeds. Include per-seed values and seed identities, expected/completed seed counts, mean, explicitly defined standard deviation, metric units, and relevant sample counts. For sample standard deviation (`ddof=1`), a single completed seed has undefined uncertainty; encode it as null/blank and explain it in Markdown rather than inventing zero.

Within each combination, write the collected individual records as `summary/metrics/results.{json,csv,md}` and aggregated statistics as `summary/metrics/average_results.{json,csv,md}`. With one combination and no task layer, this summary sits directly under the execution. For multiple combinations, the execution-level `summary/metrics/` collects a comparison table retaining each combination's identity and statistics; it must not average different combinations together. The brace notation denotes three separate files for each basename. Generate all formats from one canonical record/statistics collection; additional formats are welcome when useful. Keep machine-readable values unrounded and format human-readable tables for inspection.

Keep completed outputs if a seed fails. State whether the runner stops or continues, list failed/missing seeds, and never label a partial collection as a complete experiment. A deliberately produced partial summary must disclose its actual seed count for each group and remain distinguishable from the final summary. An optional aggregation-only command may rebuild summaries from compatible saved seed records without retraining; it must not silently include unrelated executions.

## Ablation tasks and GPU scheduling

Define one independent task for each distinct ablation parameter combination. Keep its resolved parameters and stable task identity explicit; a seed identifies a repeat within that combination, not another ablation setting. For example, two learning rates crossed with two loss weights produce four combination tasks, each with its own ordered seed repeats. Do not introduce a Cartesian product when the experiment specifies only a selected list of combinations.

Use these two scheduling modes:

- **One GPU per task, preferred when suitable.** For tasks that fit and run efficiently on one GPU, start at most one task on each GPU allocated to this experiment. Assign each task its own process/device visibility and queue remaining combinations. As a GPU becomes available, dispatch the next pending task to it. With two GPUs and four combinations, run two combinations concurrently, then fill each free slot from the queue. One task's seeds run sequentially on its assigned GPU; different combinations may progress through seeds independently.
- **Multiple GPUs for one task, sequential combinations.** If a task requires multi-GPU execution or has a strong practical justification such as memory limits or effective distributed large-model training, reserve the configured GPU group for that one combination. Launch its supported distributed implementation, run its seeds sequentially, wait for all its ranks to exit and release resources, then launch the next combination. Keep at most one combination active in this mode, even if a smaller GPU group leaves other devices unused. Do not launch a second combination alongside it unless the user explicitly changes this policy. Without supported distributed code, simply exposing more GPUs is not a valid multi-GPU implementation.

Expose the available device list and scheduling mode through the actual experiment YAML/config interface; include GPUs per task or the group when relevant. A mode selector may choose the preferred single-GPU policy when feasible, but document the evidence for choosing multiple GPUs per task. Reject incompatible device counts, duplicate device assignments, or unsupported distributed settings before launching expensive work. On a single GPU, process combination tasks sequentially. Respect externally allocated/visible GPUs and avoid allocating the same device to overlapping tasks. Bound workers and other host resources per task so GPU concurrency does not unintentionally multiply them beyond the machine's capacity.

Keep subprocess device assignments local to each task (for example, a child-specific `CUDA_VISIBLE_DEVICES`), accounting for visible-device renumbering. Log task ID, resolved combination, seed, assigned devices, mode, and completion/failure. A distributed task's ranks share that task's GPU group and must not independently launch other combinations or race to write result files.

Use distinct output locations or collision-safe writers for every combination and seed, such as `<execution>/task_<id>/seed_<seed>/`; retain the resolved parameters with the task ID. Omit the task layer for a single combination; a compatible existing layout may store multiple combinations as distinct records with collision-safe writers and explicit combination identities. Persist completed task/seed results incrementally and aggregate comparable seed repeats per combination only after the required jobs finish. A failed task must be reported with an explicit stop/continue policy; wait for or terminate its remaining child ranks before reusing its GPU group, and never declare the overall ablation complete while tasks are missing or still running.

## Training progress and logging

Use `tqdm` for training epochs or batches when progress is meaningful. Show the current epoch/step, total work when known, and a small set of useful metrics through the description/postfix; do not replace it with per-batch print statements. Keep refresh frequency reasonable. Disable animated bars when output is redirected or non-interactive, and use concise periodic log updates instead. In distributed or parallel execution, let the main process own the terminal progress display.

Use a run-specific file logger for full diagnostics and a concise console handler for user-facing status. Capture Python warnings into logging where appropriate, and route known non-actionable categories/messages to the file handler only. Apply such filtering to the console handler, so these records still reach the log. Configure relevant third-party loggers similarly, avoiding duplicate propagation. Do not blanket-ignore all warnings, redirect all stderr away from the user, or hide a warning merely because it is frequent; issues affecting correctness, numerical validity, unavailable resources, or recoverable failures remain visible.

Give status messages consistent prefixes: `[INFO]` for milestones and output locations, `[SUCCESS]` after the named operation succeeds, `[WARNING]` for an actionable issue or degraded behavior, and `[FAIL]` for a failed operation. File records should also include timestamps, level, and task/process identity when needed. Preserve exception details in the file and show the terminal a concise failure reason plus the log path. Successful training and successful plotting are separate statuses; do not report overall success after required post-processing fails.

Coordinate the console logger with `tqdm` using a compatible logging redirect or `tqdm.write` for occasional messages, rather than letting ordinary prints break the active bar. Progress indicators themselves need no status prefix, and machine-readable stdout must remain clean when it is an explicit CLI interface; put human-readable status on stderr in that case.

## Output categories and hierarchy

Organize by experiment identity first (`execution → optional task → seed`), then by artifact purpose. Use these categories at the scope that owns the content:

| Directory | Contents and boundary |
| --- | --- |
| `metadata/` | Resolved YAML config, command, code/environment provenance, task-to-parameter map, and execution/task status. Store shared context once at its owning scope and reference it from seed records. |
| `logs/` | Timestamped orchestration, training, warning, and exception logs. Keep global scheduling logs at execution scope and seed-specific logs with the seed. |
| `metrics/` | Step/epoch history, final measurements, collected records, and statistical tables. Keep equivalent `.json`, `.csv`, and `.md` exports together rather than sorting by extension. |
| `predictions/` | Optional per-sample predictions, labels, probabilities, generated text, or retained features needed for later analysis. Preserve sample IDs, split, and relevant schema/provenance. These are substantive artifacts, not disposable caches. |
| `checkpoints/` | Optional best/last trained states and state required for resuming, such as optimizer/scheduler/scaler state. Distinguish these run-generated artifacts from pretrained inputs under project-level `models/`. |
| `reports/` | Human-readable interpretation, experiment conclusions, failure/error analysis, and caveats. Markdown metric-table exports remain in `metrics/`; link to them rather than maintain independent copies of the numbers. |
| `plots/` | Figures in `pdf/` and `png/` subdirectories, plus shared chart-ready data, effective plot configs, and runnable plotting-code snapshots outside those format folders. Keep the complete replot bundle intact, with references to its source metrics. |
| `cache/` | Optional reproducible, disposable intermediates. Identify how to regenerate them; do not make this the only location for evidence or expensive outputs needed for subsequent analysis. |

Create only categories with real content. Per-seed figures/reports belong with that seed; cross-seed figures/reports belong in that combination's `summary/`. Use execution-level `summary/` for comparisons across combinations. Do not duplicate shared metadata or prediction files across scopes merely to fill the tree. Apply the same organization below project-root `smoke_test/outputs/<workflow>/<run_id>/`.

For example, a multi-combination, multi-seed workflow might produce:

```text
runs/<workflow>/
└── idea_<variant>/                 # Optional experiment intention
    └── run_<timestamp-or-id>/      # Distinct execution when reruns coexist
        ├── metadata/
        │   ├── resolved_config.yaml
        │   └── status.json
        ├── logs/
        │   └── run_<timestamp>.log
        ├── task_<id>/             # One parameter combination
        │   ├── metadata/          # Resolved combination and task status
        │   ├── seed_11/
        │   │   ├── logs/
        │   │   ├── metrics/
        │   │   │   ├── history.csv
        │   │   │   ├── results.json
        │   │   │   ├── results.csv
        │   │   │   └── results.md
        │   │   ├── predictions/   # If retained for subsequent analysis
        │   │   └── checkpoints/   # If training states are saved
        │   ├── seed_42/
        │   ├── seed_123/
        │   └── summary/           # Cross-seed aggregation for this combination
        │       ├── metrics/       # results.* and average_results.*
        │       ├── reports/
        │       └── plots/
        └── summary/               # Comparison across parameter combinations
            ├── metrics/           # comparison.{json,csv,md}
            ├── reports/
            └── plots/
```

Omit task/seed/variant layers without a real corresponding unit. A simpler single run can contain the relevant categories directly. Stable `results.*` names are useful within that execution; timestamped logs alone do not protect results from overwrite. When changing an existing output contract, update all writers, readers, configs, guide commands, aggregation, resume logic, and plotting paths together. Keep historical artifacts readable through an explicit compatibility path when needed rather than silently mixing old and new locations.

## Collision and completion behavior

Define what happens if an output already exists: choose a fresh execution directory by default, or use an explicitly requested overwrite/resume mode. A resume must check protocol/config compatibility and completed task identities. Do not combine incompatible old and new records or treat an earlier summary as the latest run's completion evidence.

For long runs, persist each completed task and its status; use atomic replacement for refreshed result files where practical. Keep incomplete data readable and label failures/partial execution. Publish a final summary only after its required task set is complete, or clearly name and mark a requested partial summary. A completion flag or manifest can make this explicit; the directory's existence cannot.

Store smoke-test configs/helpers and artifacts in `<project_root>/smoke_test/`, alongside `guide/`, `data/`, and `runs/`. Use a fresh `smoke_test/outputs/<workflow>/<run_id>/` for each execution, including its resolved config, logs, results, generated checkpoints, and plots. Smoke configs such as `smoke_test/method_quick.yaml` and supported CLI overrides must route all these writers to that output root; a logger or automatic plotting step must not fall back to formal `runs/` or `/tmp`. Reuse production implementation, keep smoke metrics out of formal aggregation, and normally ignore only generated `smoke_test/outputs/` while tracking reusable configs/helpers. Small-run metrics validate execution and output shape, not formal accuracy.

## Result records and aggregation

Choose fields that make each record interpretable without shell history:

| Context | Relevant fields |
| --- | --- |
| Identity | workflow, execution/variant ID, method, model, dataset/version/split |
| Protocol | label-map/class-name source, candidate/input scope, preprocessing or adaptation choices |
| Parameters | resolved experiment variables and hyperparameters, seed, sample limit |
| Resources | device, worker scope/count when it affects execution, duration |
| Measurements | sample count, metric name/unit, raw counts or numerators/denominators where meaningful, value |
| State | task identity, completed/failed status, error/log reference where needed |

Do not invent inapplicable fields. Reuse a resolved-config file for bulky shared context, but keep its reference unambiguous. Baseline and proposed-method results should use identifiable, compatible protocols; do not hide a protocol change in an aggregate table.

Generate formats from one canonical collection of records. JSON preserves types and nested values, CSV supports tabular analysis, and Markdown supports inspection/reporting. Multi-seed workflows provide all three for individual and aggregate results as specified above; simpler workflows can use the formats their consumers need. Do not maintain three separate computations. Retain full precision in machine-readable data and round only display values.

Specify which records are aggregated and which are excluded or missing. Record seed count, sample/task unit, and whether aggregation is weighted. Name the uncertainty measure: population/sample standard deviation, standard error, or confidence interval. Do not silently equate these or report uncertainty from an insufficient number of runs as measured zero. Preserve per-seed data so aggregation can be checked later.

## Independent replot bundle

When plotting is part of a training/evaluation workflow, run it automatically after successful computation, aggregation, and result persistence by default. Use the same plotting implementation for the automatic step and a standalone plotting entrypoint. Allow the automatic step to be disabled through a documented config/CLI option when appropriate. If plotting fails, retain the completed experiment outputs, report the plotting failure separately, and provide the standalone retry command.

The standalone entrypoint accepts saved chart-ready data and an editable plot config, including style and series-selection parameters. Changing those parameters must not require training, evaluation, or loading model checkpoints. Document both the automatic behavior and the independent redraw command in the workflow guide.

For generated research figures, put the following together under `plots/` at the owning seed or summary scope. Keep PDF and PNG outputs in separate format folders with matching figure basenames; use unique descriptive basenames or matching relative subpaths for different figures:

```text
plots/
├── comparison_data.csv
├── comparison_config.yaml
├── plot_comparison.py
├── png/
│   └── comparison.png
└── pdf/
    └── comparison.pdf             # For publication/report use
```

- Both automatic plotting and standalone redraw create the requested format directories and write to `png/<figure>.png` and `pdf/<figure>.pdf`, resolving these output paths relative to the saved plot config. Create only formats actually exported. Keep chart data, configs, and code shared outside `png/` and `pdf/`; distribute the complete `plots/` bundle rather than one image folder alone. Update output-path settings, writer code, guide commands, and report links together when adopting this layout. Apply it to seed, summary, and smoke-test plots alike.
- Save the actual full-precision chart-ready values, including uncertainty magnitudes and their meaning, before plotting. Preserve the source `metrics/` reference and aggregation definition. A chart-data snapshot belongs with its plot bundle even though the canonical metrics remain in `metrics/`.
- Save the effective plotting config, including series selection, labels, style, input path, and output formats. Resolve bundle paths relative to this config so moving the bundle or changing shell directory does not break it.
- Save runnable plotting code and any project-local helpers it requires, or make the script standalone. State external dependency/version requirements when material; copying a script that imports unavailable private project modules is not independent replotting.
- Snapshot code/config/data for this execution so later default or source-code changes do not redefine an old figure. Do not embed chart values only in plotting calls.
- Verify by redrawing from saved data/config into a separate check destination under project-root `smoke_test/outputs/`, ideally from another working directory. If independence is uncertain, copy the bundle to a fresh location there and check it without access to the original project helpers. This should not access the dataset, model, original training log, or expensive evaluation.

## Focused verification

Check meaningful behavior for what changed: an implemented entrypoint loads, invalid configs fail early, an explicit CLI override wins without editing the config, paths work under the documented base, distinct executions remain isolated, and smoke outputs match the documented contract. When changing progress/logging, check that known non-actionable warnings reach the file but not the console, actionable warnings/failures remain visible with suitable prefixes, and redirected output has no animated progress artifacts. Check incremental/partial behavior when changing long-running orchestration, aggregation on known small records when changing statistics, and both automatic post-run plotting and independent redraw when changing plot orchestration or bundles.

Use existing project checks where possible. Add automated tests for consequential parsing, aggregation, resume, or orchestration logic when warranted; do not add tests merely to assert directory names or Markdown headings. If required data, dependencies, or hardware are missing, perform available static checks and state which runtime behavior remains unverified.

For implemented multi-seed orchestration, use a bounded fixture or small run to check configured seed order, independent initialization, separate incremental outputs, and matching records across JSON/CSV/Markdown. Check aggregation against a small known set, including separate sweep groups, a missing/failed seed, and the single-seed uncertainty case. These checks verify generated project code when that code is implemented; the illustrative YAML here does not itself run an experiment.

When implementing GPU scheduling, use lightweight worker fixtures to check task dispatch, exclusive device ownership, sequential seeds, distinct task outputs, and task-failure reporting. Verify that the multi-GPU mode waits for every rank of one combination before launching another. Scheduling logic can be checked with simulated device slots; distinguish those checks from actual CUDA/distributed validation and do not launch full training merely to test the queue.
