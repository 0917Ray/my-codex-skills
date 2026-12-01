# Bar-chart configuration and reproducible data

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

When writing custom analysis or plotting code, keep expensive computations outside the plot script. Export the exact chart-ready numeric values and uncertainties (not rounded display labels) in a standalone CSV before plotting. The plot script should read only that CSV and a persisted YAML/JSON config; it must run without importing the analysis program or depending on an absolute source path. Preserve the original source location and the units/meaning of error bars in the config or accompanying research record. Smoothing and other appearance changes should not overwrite the saved values.

## Supported bundled config

```json
{
  "data": {
    "input": "comparison_data.csv",
    "source": "/path/to/original/results.csv",
    "mode": "grouped",
    "group_column": "group",
    "series_column": "series",
    "value_column": "value",
    "error_column": "error",
    "highlight_label": null
  },
  "figure": {"figsize": [6.8, 4.4], "grouped_figsize": [7.4, 4.6], "dpi": 140, "tight_layout": true},
  "bars": {"bar_width": 0.58, "group_width": 0.74, "face_alpha": 0.5, "edge_alpha": 0.95, "edge_width": 2.0},
  "errorbar": {"enabled": true, "color": "#3A3D42", "alpha": 0.82, "linewidth": 1.05, "capsize": 3.2},
  "value_labels": {"enabled": true, "format": "{:.1f}", "fontsize": 9.5},
  "axis": {"zero_baseline": true, "target_y_ticks": 6, "x_tick_rotation": 0},
  "spines": {"top": true, "right": true, "linewidth": 2.5},
  "legend": {"enabled": true, "grouped_loc": "upper center"},
  "text": {"title": null, "xlabel": null, "ylabel": null},
  "output": {"filename": "comparison.png", "bundle_dir": ".", "pdf": true, "dpi": 300, "transparent": true}
}
```

For a single chart use `data.label_column` rather than `group_column` and `series_column`. Available palette, color-mode, margin, grid, font, error-bar, value-label, and legend details are defined in `DEFAULT_CONFIG` in the bundled script; config files may override any of those existing keys. Do not advertise an option unless the code uses it. Explicitly label whether error values represent standard deviation, standard error, or a confidence interval; the script does not calculate them.

Duplicate categories or group/series pairs, nonfinite values, missing combinations, and invalid error magnitudes fail instead of being silently aggregated or replaced. Compute any aggregation upstream, then save its resulting plotted values.
