# Training progress and logging

Use `tqdm` for training epochs or batches when progress is meaningful. Show the current epoch/step, total work when known, and a small set of useful metrics through the description/postfix; do not replace it with per-batch print statements. Keep refresh frequency reasonable. Disable animated bars when output is redirected or non-interactive, and use concise periodic log updates instead. In distributed or parallel execution, let the main process own the terminal progress display.

Use a run-specific file logger for full diagnostics and a concise console handler for user-facing status. Capture Python warnings into logging where appropriate, and route known non-actionable categories/messages to the file handler only. Apply such filtering to the console handler, so these records still reach the log. Configure relevant third-party loggers similarly, avoiding duplicate propagation. Do not blanket-ignore all warnings, redirect all stderr away from the user, or hide a warning merely because it is frequent; issues affecting correctness, numerical validity, unavailable resources, or recoverable failures remain visible.

Give status messages consistent prefixes: `[INFO]` for milestones and output locations, `[SUCCESS]` after the named operation succeeds, `[WARNING]` for an actionable issue or degraded behavior, and `[FAIL]` for a failed operation. File records should also include timestamps, level, and task/process identity when needed. Preserve exception details in the file and show the terminal a concise failure reason plus the log path. Successful training and successful plotting are separate statuses; do not report overall success after required post-processing fails.

Coordinate the console logger with `tqdm` using a compatible logging redirect or `tqdm.write` for occasional messages, rather than letting ordinary prints break the active bar. Progress indicators themselves need no status prefix, and machine-readable stdout must remain clean when it is an explicit CLI interface; put human-readable status on stderr in that case.

## Verify changed logging

Check that known non-actionable warnings reach the file but not the console, actionable warnings and failures remain visible, and redirected output contains no animated progress artifacts.
