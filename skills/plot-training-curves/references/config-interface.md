# Training-curve configuration and reproducible data

## Config format and validation

Prefer YAML for new project configs; the bundled reader accepts YAML/YML with PyYAML and JSON without it. Both formats use the same keys and validation. The bundled effective snapshot remains `<stem>_config.json` for backward compatibility and dependency-light redraw; existing JSON configs remain valid. Custom code should preserve an established consumer format rather than requiring a format migration.

Precedence is defaults < config < explicitly supplied CLI flags; omitted flags preserve config values. Unknown fields (including nested typos), malformed sections, invalid types, nonfinite numbers, out-of-range alpha/size/width settings, invalid modes, and conflicting axis limits fail before data loading/rendering, with the field path in the error. Booleans are not numbers, and strings such as `"false"` are not booleans. All supported fields are declared in `DEFAULT_CONFIG`; do not add undocumented keys expecting them to be ignored.

## Bundle layout and path rules

`--bundle-dir plots --output comparison.png --pdf` creates:

```text
plots/
├── comparison_data.csv
├── comparison_config.json
├── comparison_plot.py
├── png/comparison.png
└── pdf/comparison.pdf
```

The training script uses the same layout and adds mode-specific suffixes to image basenames for `all-separate`, while sharing one data/config/script bundle. Create only image-format folders actually exported.

- CLI positional input, `--output`, and `--bundle-dir` are relative to the shell directory. Config-specified `data.input`, `output.filename`, and `output.bundle_dir` are relative to the config directory. `data.source` is provenance only and is not read for redraw.
- An explicit `--bundle-dir` chooses the destination and `--output` supplies the basename. Without it, explicit `--output` chooses its own parent directory, overriding a saved `output.bundle_dir`. Otherwise use config `output.bundle_dir`, falling back to the parent of config `output.filename`. A trailing `png/` or `pdf/` in an inferred output parent denotes the format folder and is removed when choosing the bundle root.
- `--output` / `output.filename` accepts a PNG filename or extensionless stem; use `--pdf` / `output.pdf: true` for the matching PDF. Existing flat JSON configs still load, but new exports use the classified layout.
- If the normal snapshot path equals the supplied config path, preserve that input file and write the effective settings to `<stem>_render_config.json`. Temporary CLI overrides therefore do not rewrite the input config.
- Saved snapshots use `output.bundle_dir: "."`, the image basename, and a relative chart-data path. Run `python <bundle>/comparison_plot.py --config <bundle>/comparison_config.json` from any working directory, or move the entire bundle first. Data/config/code stay outside the image-format folders.
- Restyling reads saved chart-ready values, preserves their bytes, and does not require the source log, dataset, model, or analysis pipeline. Keep the complete bundle together.

When generating curves from custom training or analysis code, persist the plotted x/metric values with full numeric precision before any visual smoothing. Do not make the plotting script import the training pipeline or recalculate expensive results. Keep paths relative to the config, retain the original source reference, and test replotting with the original log unavailable. Do not interpolate missing validation values or imply that a smoothed series is the observed data.

## Supported bundled config

```json
{
  "data": {
    "input": "training_data.csv",
    "source": "/path/to/original/trainer_state.json",
    "x": "x",
    "train_loss_key": "train_loss",
    "val_loss_key": "val_loss",
    "lr_key": "learning_rate"
  },
  "plot": {"mode": "all-separate", "smooth": 7, "title": null, "titles": {"training-loss": "(a) Training Loss", "validation-loss": "(b) Validation Loss", "train-vs-val": "(c) Training vs. Validation Loss", "lr-schedule": "(d) Learning Rate Schedule"}},
  "figure": {"figsize": [7.2, 4.6], "panel_figsize": [7.4, 5.8], "dpi": 300, "spine_width": 2.5, "transparent": true},
  "series": {
    "train_loss": {"color": "#5E887E", "linewidth": 2.0, "line_alpha": 0.92, "marker": "s", "marker_size": 5.0},
    "val_loss": {"color": "#BA6580", "linewidth": 2.0, "line_alpha": 0.92, "marker": "^", "marker_size": 5.2},
    "lr": {"color": "#5B7CA7", "linewidth": 2.0, "line_alpha": 0.92, "marker": "D", "marker_size": 4.8}
  },
  "axis": {"xlabel": "Step", "x_integer": true, "xlim": null, "ylim": null, "grid": true, "target_x_ticks": 9, "target_y_ticks": 7},
  "legend": {"enabled": true, "loc": "best"},
  "output": {"filename": "training_curves.png", "bundle_dir": ".", "pdf": true}
}
```

The supported modes are `auto`, `training-loss`, `validation-loss`, `train-vs-val`, `lr-schedule`, `all-separate`, and `loss-and-lr-panels`. All fields and series marker alpha/edge settings are defined in `DEFAULT_CONFIG` in the bundled script. Do not promise controls absent from that config. `all-separate` requires all three metrics; choose only the available figures when a log does not contain them. A missing or invalid x value on a metric record fails; use `--x index` only when record index is intentionally the experimental x-axis, not as a silent replacement for missing steps.

## Sparse metrics, step identity, and smoothing

A missing metric key, JSON `null`, or an empty/whitespace CSV cell is an absent observation; keep it absent in the chart-data CSV. A nonempty malformed value, boolean, NaN, or infinity is an invalid measurement and fails. Never interpolate sparse validation observations. An observed metric still needs a finite x value.

Within each metric, x must increase strictly in input order. Separate train/eval observations may share a step, but duplicate x for the same metric or a decreasing x fails, including concatenated/restarted runs. Select one run or explicitly prepare a documented cumulative-step/deduplication policy upstream. The script never silently sorts, offsets, averages, or removes observations. Use `--x index` only when row order is the intended experimental axis.

`plot.smooth` / `--smooth` is a positive integer counting observations in a centered moving average for training loss. Interior windows contain exactly that many points (capped by series length); even windows include one extra point to the left, and boundaries shrink to available points. Window 1 preserves the raw values. Display raw training data faintly when smoothing; validation values and learning-rate values remain unsmoothed. The saved chart data always retains full-precision raw observations.
