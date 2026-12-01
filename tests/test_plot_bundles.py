"""Behavioral checks for portable, data-preserving figure bundles."""

import csv
import importlib.util
import shutil
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BAR = ROOT / "skills/plot-bar-charts/scripts/plot_bar_charts.py"
TRAINING = ROOT / "skills/plot-training-curves/scripts/plot_training_curves.py"


class PlotBundleTests(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.directory = Path(self.scratch.name)

    def run_plot(self, script, *args, success=True, cwd=None):
        result = subprocess.run(
            [sys.executable, str(script), *(str(arg) for arg in args)],
            cwd=cwd or self.directory, text=True, capture_output=True,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
        return result

    def write_csv(self, name, fields, rows):
        path = self.directory / name
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(fields)
            writer.writerows(rows)
        return path

    def redraw_without_source(self, stem, change):
        data = self.directory / f"{stem}_data.csv"
        config_path = self.directory / f"{stem}_config.json"
        script = self.directory / f"{stem}_plot.py"
        self.assertTrue(data.exists() and config_path.exists() and script.exists())
        before = data.read_bytes()
        mtime = data.stat().st_mtime_ns
        image = self.directory / "png" / (f"{stem}.png" if (self.directory / "png" / f"{stem}.png").exists() else f"{stem}_a_train_loss.png")
        image_before = image.read_bytes()
        config = json.loads(config_path.read_text(encoding="utf-8"))
        self.assertTrue(Path(config["data"]["source"]).is_absolute())
        change(config)
        config_path.write_text(json.dumps(config), encoding="utf-8")
        self.run_plot(script, "--config", config_path, cwd=ROOT)
        self.assertEqual(data.read_bytes(), before)
        self.assertEqual(data.stat().st_mtime_ns, mtime)
        self.assertNotEqual(image.read_bytes(), image_before)

    def test_single_bar_replots_without_analysis(self):
        source = self.write_csv("source.csv", ["method", "score", "std"],
                                [["Base", "0.7100000000001", 0.02], ["Ours", 0.83, 0.01]])
        output = self.directory / "single.png"
        self.run_plot(BAR, source, "--mode", "single", "--label-column", "method",
                      "--value-column", "score", "--error-column", "std", "--output", output)
        source.unlink()
        self.redraw_without_source("single", lambda config: config["bars"].update(bar_width=0.42))
        self.assertTrue((self.directory / "png" / output.name).exists())
        self.assertIn("0.7100000000001", (self.directory / "single_data.csv").read_text())

    def test_grouped_bar_replots_without_analysis(self):
        source = self.write_csv("source.csv", ["dataset", "method", "score"],
                                [["A", "Base", 0.5], ["A", "Ours", 0.7],
                                 ["B", "Base", 0.6], ["B", "Ours", 0.8]])
        self.run_plot(BAR, source, "--mode", "grouped", "--group-column", "dataset",
                      "--series-column", "method", "--value-column", "score",
                      "--output", self.directory / "grouped.png")
        source.unlink()
        self.redraw_without_source("grouped", lambda config: config["figure"].update(grouped_figsize=[8, 5]))

    def test_training_multiple_and_single_replot(self):
        source = self.write_csv("source.csv", ["step", "loss", "eval_loss", "learning_rate"],
                                [[1, 1.9, "", 0.001], [2, 1.7, 1.8, 0.0008],
                                 [3, 1.5, "", 0.0005], [4, 1.3, 1.4, 0.0002]])
        self.run_plot(TRAINING, source, "--mode", "all-separate", "--output", self.directory / "curves.png")
        source.unlink()
        self.redraw_without_source("curves", lambda config: config["plot"].update(smooth=3))
        self.assertTrue((self.directory / "png/curves_d_lr_schedule.png").exists())
        config_path = self.directory / "curves_config.json"
        config = json.loads(config_path.read_text())
        config["plot"]["mode"] = "validation-loss"
        config_path.write_text(json.dumps(config))
        self.run_plot(self.directory / "curves_plot.py", "--config", config_path,
                      "--output", self.directory / "validation.png")
        self.assertTrue((self.directory / "png/validation.png").exists())
        self.assertEqual(config["axis"]["xlabel"], "Step")

    def test_bar_rejects_duplicates_missing_pairs_and_invalid_errors(self):
        cases = [
            ([["A", "X", 1], ["A", "X", 2]], "duplicate"),
            ([["A", "X", 1], ["A", "Y", 2], ["B", "X", 3]], "Missing"),
        ]
        for rows, message in cases:
            with self.subTest(message=message):
                source = self.write_csv("bad.csv", ["group", "series", "value"], rows)
                result = self.run_plot(BAR, source, "--mode", "grouped", "--group-column", "group",
                                       "--series-column", "series", "--value-column", "value", success=False)
                self.assertIn(message, result.stderr)
        source = self.write_csv("bad_error.csv", ["label", "value", "error"], [["A", 2, -1]])
        result = self.run_plot(BAR, source, "--mode", "single", "--label-column", "label",
                               "--value-column", "value", "--error-column", "error", success=False)
        self.assertIn("invalid nonnegative", result.stderr)

    def test_training_rejects_missing_x_and_required_series(self):
        source = self.write_csv("missing_x.csv", ["step", "loss", "eval_loss"], [[1, 1.1, ""], ["", 0.9, ""]])
        result = self.run_plot(TRAINING, source, "--mode", "training-loss", success=False)
        self.assertIn("missing or invalid step", result.stderr)
        source = self.write_csv("no_val.csv", ["step", "loss", "learning_rate"], [[1, 1.1, 0.001]])
        result = self.run_plot(TRAINING, source, "--mode", "all-separate", success=False)
        self.assertIn("validation loss", result.stderr)

    def test_bundle_name_cannot_overwrite_raw_input(self):
        source = self.write_csv("figure_data.csv", ["method", "score"], [["A", 0.5]])
        original = source.read_bytes()
        result = self.run_plot(BAR, source, "--mode", "single", "--label-column", "method",
                               "--value-column", "score", "--output", self.directory / "figure.png",
                               success=False)
        self.assertIn("conflicts", result.stderr)
        self.assertEqual(source.read_bytes(), original)
        source = self.write_csv("curve_data.csv", ["step", "loss"], [[1, 0.5]])
        original = source.read_bytes()
        result = self.run_plot(TRAINING, source, "--mode", "training-loss",
                               "--output", self.directory / "curve.png", success=False)
        self.assertIn("conflicts", result.stderr)
        self.assertEqual(source.read_bytes(), original)


    def test_bundle_formats_and_relocation(self):
        for script, fields, rows, options in [
            (BAR, ["label", "score"], [["A", 0.5]], ["--mode", "single", "--label-column", "label", "--value-column", "score"]),
            (TRAINING, ["step", "loss"], [[1, 1.5], [2, 0.5]], ["--mode", "training-loss"]),
        ]:
            with self.subTest(script=script.name):
                source = self.write_csv("raw.csv", fields, rows)
                bundle = self.directory / script.stem
                self.run_plot(script, source, *options, "--bundle-dir", bundle, "--output", "figure.png", "--pdf")
                self.assertTrue((bundle / "png/figure.png").exists())
                self.assertTrue((bundle / "pdf/figure.pdf").exists())
                self.assertFalse((bundle / "png/figure_config.json").exists())
                source.unlink()
                moved = self.directory / (script.stem + "_moved")
                shutil.move(str(bundle), moved)
                data = moved / "figure_data.csv"
                original = (data.read_bytes(), data.stat().st_mtime_ns)
                config_path = moved / "figure_config.json"
                config = json.loads(config_path.read_text())
                config["figure"]["figsize"] = [5, 4]
                config_path.write_text(json.dumps(config))
                (moved / "png/figure.png").unlink()
                (moved / "pdf/figure.pdf").unlink()
                self.run_plot(moved / "figure_plot.py", "--config", config_path, cwd=ROOT)
                self.assertTrue((moved / "png/figure.png").exists())
                self.assertTrue((moved / "pdf/figure.pdf").exists())
                self.assertEqual((data.read_bytes(), data.stat().st_mtime_ns), original)
                self.assertFalse(bundle.exists())

    def test_legacy_output_path_and_cli_override(self):
        source = self.write_csv("source.csv", ["step", "loss"], [[1, 1], [2, 0.5]])
        bundle = self.directory / "plots"
        self.run_plot(TRAINING, source, "--mode", "training-loss", "--output", bundle / "png/curve.png", "--pdf")
        self.assertTrue((bundle / "pdf/curve.pdf").exists())
        config = bundle / "curve_config.json"
        replacement = self.directory / "replacement/changed.png"
        self.run_plot(bundle / "curve_plot.py", "--config", config, "--output", replacement, cwd=ROOT)
        self.assertTrue((replacement.parent / "png/changed.png").exists())
        self.assertTrue((replacement.parent / "pdf/changed.pdf").exists())
        self.assertFalse((bundle / "png/changed.png").exists())

    def test_sparse_json_nulls_preserve_observations(self):
        source = self.directory / "trainer.json"
        source.write_text(json.dumps({"log_history": [
            {"step": 1, "loss": 2.123456789012345, "eval_loss": None},
            {"step": 1, "eval_loss": 2.4},
            {"step": 2, "loss": 1.2, "eval_loss": "  "},
            {"step": 3, "loss": 1.0, "eval_loss": 1.4},
        ]}))
        self.run_plot(TRAINING, source, "--mode", "train-vs-val", "--output", self.directory / "curve.png")
        with (self.directory / "curve_data.csv").open() as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual([row["val_loss"] for row in rows], ["", "2.4", "", "1.4"])
        self.assertEqual(float(rows[0]["train_loss"]), 2.123456789012345)
        source.unlink()
        self.run_plot(self.directory / "curve_plot.py", "--config", self.directory / "curve_config.json")

    def test_training_rejects_restarted_and_duplicate_metric_steps(self):
        for steps in ([1, 2, 1, 2], [1, 1], [2, 1]):
            with self.subTest(steps=steps):
                source = self.write_csv("restarted.csv", ["step", "loss"], [[s, i + 0.5] for i, s in enumerate(steps)])
                result = self.run_plot(TRAINING, source, "--mode", "training-loss", success=False)
                self.assertIn("strictly increasing", result.stderr)
                self.assertFalse((self.directory / "png").exists())

    def test_training_rejects_invalid_present_measurements(self):
        for value in ("NaN", "bad", True, float("inf")):
            with self.subTest(value=value):
                source = self.directory / "invalid.json"
                source.write_text(json.dumps([{"step": 1, "loss": value}]))
                result = self.run_plot(TRAINING, source, "--mode", "training-loss", success=False)
                self.assertIn("invalid loss", result.stderr)

    def test_smoothing_uses_exact_window_without_changing_raw_values(self):
        spec = importlib.util.spec_from_file_location("training_under_test", TRAINING)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        try:
            spec.loader.exec_module(module)
            raw = module.np.array([0., 1., 4., 9., 16., 25., 36.])
            before = raw.copy()
            expected_windows = {
                1: [0, 1, 4, 9, 16, 25, 36],
                2: [0, 0.5, 2.5, 6.5, 12.5, 20.5, 30.5],
                3: [0.5, 5/3, 14/3, 29/3, 50/3, 77/3, 30.5],
                4: [0.5, 5/3, 3.5, 7.5, 13.5, 21.5, 77/3],
                5: [5/3, 3.5, 6, 11, 18, 21.5, 77/3],
                20: [3.5, 6, 55/6, 13, 91/6, 18, 21.5],
            }
            for window, expected in expected_windows.items():
                with self.subTest(window=window):
                    module.np.testing.assert_allclose(module.moving_average(raw, window), expected)
            module.np.testing.assert_array_equal(raw, before)
        finally:
            sys.modules.pop(spec.name, None)

    def test_config_validation_reports_field_before_loading_data(self):
        cases = [
            (BAR, {"bars": {"bar_wdith": 0.2}}, "bars.bar_wdith"),
            (BAR, {"bars": {"face_alpha": 2}}, "bars.face_alpha"),
            (BAR, {"bars": {"bar_width": 0}}, "bars.bar_width"),
            (BAR, {"legend": {"ncol": True}}, "legend.ncol"),
            (BAR, {"output": {"pdf": "false"}}, "output.pdf"),
            (TRAINING, {"plot": {"smoth": 4}}, "plot.smoth"),
            (TRAINING, {"plot": {"smooth": True}}, "plot.smooth"),
            (TRAINING, {"plot": {"mode": "typo"}}, "plot.mode"),
            (TRAINING, {"axis": {"xlim": [2, 1]}}, "axis.xlim"),
            (TRAINING, {"figure": {"figsize": [7, -1]}}, "figure.figsize"),
            (TRAINING, {"figure": {"dpi": float("nan")}}, "figure.dpi"),
            (TRAINING, {"series": {"train_loss": {"marker_size": -1}}}, "series.train_loss.marker_size"),
            (TRAINING, {"legend": None}, "legend"),
        ]
        for script, values, field in cases:
            with self.subTest(field=field):
                config = self.directory / "bad.json"
                config.write_text(json.dumps(values))
                result = self.run_plot(script, self.directory / "nonexistent.csv", "--config", config, success=False)
                self.assertIn(field, result.stderr)
                self.assertNotIn("FileNotFoundError", result.stderr)
        self.assertFalse((self.directory / "png").exists())


    def test_cli_override_preserves_input_bundle_config(self):
        for script, fields, rows, options, section, change in [
            (BAR, ["label", "score"], [["A", 0.5]], ["--mode", "single", "--label-column", "label", "--value-column", "score"], "text", ["--title", "Updated"]),
            (TRAINING, ["step", "loss"], [[1, 1.5], [2, 0.5]], ["--mode", "training-loss"], "plot", ["--smooth", "2"]),
        ]:
            with self.subTest(script=script.name):
                source = self.write_csv("raw.csv", fields, rows)
                bundle = self.directory / script.stem
                self.run_plot(script, source, *options, "--bundle-dir", bundle, "--output", "figure.png")
                config_path = bundle / "figure_config.json"
                original = config_path.read_bytes()
                self.run_plot(bundle / "figure_plot.py", "--config", config_path, *change, cwd=ROOT)
                self.assertEqual(config_path.read_bytes(), original)
                effective = json.loads((bundle / "figure_render_config.json").read_text())
                if section == "text":
                    self.assertEqual(effective[section]["title"], "Updated")
                else:
                    self.assertEqual(effective[section]["smooth"], 2)

    def test_yaml_and_json_share_interface_and_path_rules(self):
        for script, body, fields, rows in [
            (BAR, "data:\n  input: source.csv\n  mode: single\n  label_column: method\n  value_column: score\n", ["method", "score"], [["A", 0.5]]),
            (TRAINING, "data:\n  input: source.csv\nplot:\n  mode: training-loss\n  smooth: 2\n", ["step", "loss"], [[1, 2], [2, 1]]),
        ]:
            with self.subTest(script=script.name):
                folder = self.directory / script.stem
                folder.mkdir()
                source = folder / "source.csv"
                with source.open("w", newline="") as handle:
                    writer = csv.writer(handle)
                    writer.writerow(fields)
                    writer.writerows(rows)
                config = folder / "settings.yaml"
                config.write_text(body + "output:\n  bundle_dir: figures\n  filename: curve.png\n  pdf: true\n")
                original = config.read_bytes()
                self.run_plot(script, "--config", config, cwd=ROOT)
                bundle = folder / "figures"
                self.assertTrue((bundle / "png/curve.png").exists())
                self.assertTrue((bundle / "pdf/curve.pdf").exists())
                self.assertEqual(config.read_bytes(), original)
                source.unlink()
                self.run_plot(bundle / "curve_plot.py", "--config", bundle / "curve_config.json", cwd=ROOT)


if __name__ == "__main__":
    unittest.main()
