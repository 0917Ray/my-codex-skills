# Independent replot bundle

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

The bundled `plot-bar-charts` and `plot-training-curves` tools accept YAML/JSON configs. Their saved effective snapshot is `<stem>_config.json` for compatibility and requires no YAML dependency to redraw. Use `--bundle-dir <owning-scope>/plots --output <figure>.png` (and `--pdf` when needed); both image formats and companion files follow the layout above. A custom new project config should normally be YAML, preserving an established consumer format where needed.
