# Output categories and hierarchy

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

Generate formats from one canonical collection of records. JSON preserves types and nested values, CSV supports tabular analysis, and Markdown supports inspection/reporting. Multi-seed workflows provide all three for individual and aggregate results as specified in [multi-seed-experiments.md](multi-seed-experiments.md); simpler workflows can use the formats their consumers need. Do not maintain three separate computations. Retain full precision in machine-readable data and round only display values.

Specify which records are aggregated and which are excluded or missing. Record seed count, sample/task unit, and whether aggregation is weighted. Name the uncertainty measure: population/sample standard deviation, standard error, or confidence interval. Do not silently equate these or report uncertainty from an insufficient number of runs as measured zero. Preserve per-seed data so aggregation can be checked later.

For ordered seeds, export names and aggregation rules, read [multi-seed-experiments.md](multi-seed-experiments.md) only when implementing that behavior. For automatic plotting and independently movable bundles, read [replot-bundles.md](replot-bundles.md) when changing plot generation.
