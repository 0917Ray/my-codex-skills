---
name: research-project-workflow
description: Design or revise reproducible research and machine-learning experiment workflows, including project layout, experiment execution, result contracts, and step-by-step CLI guides. Use for scaffolding research projects, adding experiments, or reviewing these workflows; apply only relevant conventions to focused code or documentation changes.
---

# Research Project Workflow

Connect the affected workflow: `README / guide → config → entrypoint → inputs → run outputs → summary / plots`. Deliver runnable, traceable code and commands at the scale requested.

## Choose the change scope

| Task | Apply and read |
| --- | --- |
| New project | Build only the layers needed for its first runnable workflow. Read [layout-and-docs](references/layout-and-docs.md), then only the contracts for implemented features. |
| Add an experiment | Extend its actual config, entrypoint, output contract, and guide together; reuse existing implementation. Read the relevant contracts below. |
| Focused code/config/plot fix | Inspect the affected caller and consumer; load only that contract. Preserve unrelated files, environment setup, and layouts. Do not scaffold a new framework or rewrite every guide. |
| Write or update a guide | Read [step-by-step-guides](references/step-by-step-guides.md). Inspect the actual CLI/configs; read execution or artifact contracts only for the behavior being documented. |
| Review only | Inspect real paths and consumers, distinguish observations from proposals, and prioritize broken execution/reproduction contracts. Report findings; edit only when implementation/refactoring is requested. |

For an existing project, inspect tracked files and relevant local/ignored asset metadata as needed; avoid loading datasets or weights just to map the workflow. Distinguish the working tree from committed/remote state. Keep a one-off script small; extract a shared package only when reuse or complexity warrants it. Do not create empty layers or fictitious entrypoints.

## Requirements, defaults, and examples

The personal conventions below apply when creating or changing their corresponding behavior. Honor the user's current explicit instructions. On existing projects, preserve unaffected workflows; make a targeted, compatible change rather than using a convention to justify repository-wide migration.

- **Environment setup:** use Conda exclusively whenever creating or revising Python setup. Install into a named environment, never `base` or system Python. `python -m pip` is allowed for pip-only packages inside that environment. Reuse consistent dependency declarations; if Conda is unavailable, state the prerequisite instead of substituting another manager. A focused code fix does not require rebuilding an environment.
- **Smoke tests:** reusable configs/helpers belong in project-root `smoke_test/`, a sibling of `guide/`, `data/`, and `runs/`. Generated artifacts go in `smoke_test/outputs/<workflow>/<run_id>/`, never nested under another test directory, formal `runs/`, or `/tmp`. Reuse production implementation; track reusable setup and normally ignore only generated outputs.
- **Experiment repeats:** one invocation runs the configured ordered seeds sequentially within each parameter combination, independently initializing each seed. Persist per-seed records and export individual/aggregate results in JSON, CSV, and Markdown from the same records. Clearly distinguish incomplete results and define uncertainty.
- **Ablations:** each distinct parameter combination is one task. Prefer one task per assigned GPU when suitable, queuing the rest. When a task requires or strongly benefits from distributed execution, reserve its configured GPU group for one combination at a time, run its seeds sequentially, and wait for every rank before starting the next combination. Base the choice on actual memory, implementation, and scaling needs.
- **Artifacts:** organize by execution → optional task → optional seed → purpose. Use `metadata/`, `logs/`, `metrics/`, `reports/`, `plots/`; add `predictions/`, `checkpoints/`, or disposable `cache/` only when needed. Equivalent metric JSON/CSV/Markdown stay in `metrics/`. Keep cross-seed summaries within the combination and cross-combination comparisons at execution scope.
- **Plots:** normally plot after successful computation and result persistence. Also provide independent redraw from full-precision chart data, editable config, and runnable code kept together at the owning `plots/` root. Images go in `plots/png/` and `plots/pdf/` with matching basenames. Restyling must not restart training/evaluation.
- **Runtime output:** use `tqdm` where suitable, disable animation in non-interactive runs, route known non-actionable warnings to file logs, and keep actionable warnings/failures visible. Use appropriate `[INFO]`, `[SUCCESS]`, `[WARNING]`, and `[FAIL]` status prefixes without corrupting progress bars or machine-readable stdout.

Defaults that can adapt to the established project include the package structure, entrypoint names, run-ID scheme, and guide organization. Prefer YAML for new experiment/plot configs, while retaining a format required by an existing consumer or established tool. `README.md` is the map and shortest startup path; `guide/` (or the existing equivalent) holds detailed instructions. All sample trees, filenames, config keys, and commands in references are illustrations: implement only needed features and replace examples with actual interfaces.

## Read the affected contract

- Config parsing, precedence, paths, or provenance: [configuration-and-paths](references/configuration-and-paths.md).
- Seed loops, independent state, exports, or cross-seed statistics: [multi-seed-experiments](references/multi-seed-experiments.md).
- Ablation dispatch or distributed resource ownership: [gpu-scheduling](references/gpu-scheduling.md).
- Progress bars, warning routing, or console/file handlers: [progress-and-logging](references/progress-and-logging.md).
- Output writers, summary scopes, collision/completion state, or metric records: [results-and-artifacts](references/results-and-artifacts.md).
- Automatic plotting, standalone redraw, or bundle paths: [replot-bundles](references/replot-bundles.md).

Do not load all references for a small edit. When a feature spans contracts (for example, adding a multi-seed runner also changes result writers), read the additional relevant contract and update that chain together.

## Guides and completion

Guides teach actual commands in order: Conda setup → dataset/checkpoint preparation → bounded validation/smoke run → formal execution and config alternatives/CLI overrides → result inspection → independent redraw. Each step states its purpose, prerequisites, working directory/environment, and observable success check. Link shared preparation rather than duplicating it. Never invent flags, download URLs, or successful results.

Verify only the changed chain using appropriate config/import checks, bounded fixtures or smoke runs, output inspection, and independent redraw where relevant. Keep smoke metrics out of formal summaries. Match affected commands, imports, README links, config paths, packaging, and ignore rules to the implementation. Report checks actually run and missing inputs/hardware separately; static plausibility is not runtime verification.

Keep stable reproduction facts distinct from optional research hypotheses/process notes. Preserve the reproducible Git skeleton (code, configs, guides, dependency declarations, small protocol metadata); normally exclude large assets and generated outputs while honoring deliberate DVC/LFS/release arrangements. Ignoring tracked files does not untrack them. This skill does not authorize commits, pushes, uploads, asset deletion, or global skill installation.

Briefly report the changed workflow, verification, and remaining prerequisites. Save a separate architecture report only when requested or useful to the agreed deliverable.
