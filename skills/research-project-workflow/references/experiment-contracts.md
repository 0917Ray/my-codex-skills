# Experiment contract index

Compatibility entrypoint for earlier references. Read only the contract needed for the affected behavior:

- [Configuration and paths](configuration-and-paths.md): config format, validation, precedence, and provenance.
- [Sequential multi-seed experiments](multi-seed-experiments.md): independent repeats, incremental exports, and statistics.
- [Ablation GPU scheduling](gpu-scheduling.md): task/device ownership and sequential multi-GPU combinations.
- [Progress and logging](progress-and-logging.md): progress bars, warning routing, and status prefixes.
- [Results and artifacts](results-and-artifacts.md): purpose-based categories, execution/task/seed hierarchy, collisions, completion, and records.
- [Independent replot bundles](replot-bundles.md): automatic plotting, movable snapshots, and format-specific image folders.

Use the existing project checks or a bounded fixture for the behavior being changed. Report unavailable data, dependencies, and hardware; do not present static inspection as a successful run.
