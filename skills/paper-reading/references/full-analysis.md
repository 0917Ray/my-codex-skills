# Full paper analysis

Read for a complete paper explanation, method walkthrough, or experiment audit. Apply the shared evidence and Markdown rules in `SKILL.md`; adapt the depth and sections to the actual paper type.

## Reading workflow

Use the full sequence for a complete review. For a focused question, apply only the steps needed to establish its answer and evidence boundary.

1. **Inventory the source.** Record title, venue/year if available, task, domain, paper type (method, analysis, theory, benchmark, or survey), and which sections or pages are inaccessible. Note whether the file is text-based or scanned.
2. **Build a claim map.** For each central claim, record the claim, its evidence location, evidence status, and the strongest caveat. This prevents abstract-level summaries from replacing the actual results.
3. **Reconstruct the problem.** Identify the input, output, training signal, evaluation protocol, source/target domains if applicable, label assumptions, and what existing bottleneck motivates the work.
4. **Reconstruct the method.** Follow the data from input to output. Transcribe only equations that appear in the paper, define every symbol, state the optimization target, and connect each loss or module to the problem it addresses. Keep training and inference separate.
5. **Audit the experiments.** Extract datasets, scale, splits, domains/classes, model and training settings, metrics and their direction, baselines, seeds or standard deviations, ablations, oracle/upper-bound settings, and qualitative results. Check whether the comparison is fair and whether the reported experiment tests the stated hypothesis.
6. **Test the conclusion boundary.** Compare each conclusion with its evidence. Identify assumptions, failure cases, computational cost, sensitivity, missing controls, and what the experimental coverage cannot establish.
7. **Write the analysis in a structure suited to the paper and question.** Put uncertainty next to the affected statement rather than hiding it in a generic disclaimer. If saving Markdown, check its math delimiters before handing it over.


## Method reconstruction rules

When describing `A - Action`, include the following if the paper reports them:

- problem notation and the meaning of each input, output, label, domain, and parameter;
- model components and the order in which data passes through them;
- training objective, each loss term, optimization target, and how the terms are combined;
- data preprocessing, sampling, augmentation, pseudo-labeling, memory/update rules, or other non-obvious steps;
- inference-time inputs, outputs, post-processing, and any difference from training;
- which module addresses which bottleneck and how the modules interact.

Use the exact equation number when available. Explain an equation in words after displaying it, but do not derive a formula the paper does not give. If an implementation detail is inferred from a diagram or pseudocode, label it as an inference and cite that source.

## Experiment and number rules

- Report the actual method, strongest baseline, ablation variants, oracle/theoretical upper bound, and qualitative visualization separately. Do not merge them into one “best result.”
- Preserve the paper's units, rounding, split, and metric definition. Say whether a metric is higher-is-better or lower-is-better.
- Compute a relative improvement only when the compared values use the same setting and the denominator is meaningful. For a higher-is-better metric use `(method - baseline) / |baseline|`; for a lower-is-better metric use `(baseline - method) / |baseline|`. Label the value `按表中数值计算`, retain the paper's reported value separately, and avoid calculating when the paper gives incomparable averages or missing denominators. For percentages, distinguish percentage-point differences from relative percentage changes.
- Treat mean ± standard deviation, confidence intervals, and single-run numbers differently. Do not claim statistical significance unless the paper provides an appropriate statistical test.
- If two locations in the paper disagree, show both values and locations, say whether the difference may be rounding or a real inconsistency, and do not silently choose one.
- If the paper omits a requested item, write `未报告` or `不适用`; do not fill it from common practice or another paper.

## Response structure

Answer in Chinese. For a full method-paper review, the sections below are a useful default, not a compulsory template. Combine or omit sections that do not serve the question or paper type (e.g. no artificial ablation table for a survey or theory paper). For a targeted question, answer it directly with evidence and limits, without generating a full review. Retain the distinction between motivation, method, actual results, and unsupported interpretation.

### 1. 一句话核心结论

In one sentence state the research problem, core method, and main result. Include a locator if the sentence contains a precise number.

### 2. STAR 总结

#### S - Situation

Briefly explain the background, task definition, inputs/outputs, and only the domain terms needed to understand the paper. Assume the reader knows basic machine learning but not this domain. Avoid unrelated history.

#### T - Task

State the specific problem, the bottleneck in existing approaches, the paper's assumptions, and what success would mean. Separate the authors' stated motivation from your interpretation.

#### A - Action

Walk through the complete method and data flow. Preserve core equations using `$...$` and `$$...$$` in the Markdown file, define symbols, explain each objective and module, and distinguish training from inference. Explicitly mark details as `未报告` or `基于图/伪代码的推断` when necessary.

#### R - Result

When present and relevant, distinguish:

- actual method results;
- strongest baseline;
- ablation results and what each ablation tests;
- oracle or theoretical upper-bound results;
- qualitative visualization or case-study results.

For every important number give the table/figure/section locator and identify whether it is a mean, standard deviation, interval, or single run.

### 3. 独立实验总结

Use tables when they make multiple experiments or settings easier to compare. For a full empirical audit, cover:

1. an experiment setup table with task, dataset and scale, source/target domains and class split when relevant, model/training settings, metric direction, and baselines;
2. a results table with the paper's main results, standard deviations or intervals, comparable relative improvement when it can be calculated, and the locator;
3. an ablation table with the removed/changed component, result, and the conclusion it can or cannot support.

Do not add empty columns or tables for inapplicable domains, class splits, or ablations. State `未报告` for missing information that matters to the conclusion. Keep oracle, upper-bound, and qualitative results separate from ordinary baselines.

### 4. 论文的观察、假设和推导链

Present a chain with explicit labels:

`作者直接观察到的现象 → 提出的假设 → 假设如何变成算法或损失 → 哪个实验验证它 → 验证强度与剩余替代解释`

Use `作者推测` when the paper proposes an interpretation without directly isolating it experimentally. An ablation may show that a component helps, but it does not automatically prove the author's entire causal explanation.

### 5. 局限性与结论边界

Separate:

- limitations explicitly acknowledged by the paper;
- risks reasonably inferred from the experiments.

Discuss dependence on assumptions, likely failure scenarios, compute/data cost, hyperparameter or seed sensitivity, missing baselines/controls, and the breadth of datasets, domains, and metrics. Tie each point to evidence or label it as an inference.

### 6. 适合复述的精简版本

Write one coherent paragraph covering the background, core idea, method, and result. Keep the method name and the most defensible result, and do not overclaim beyond the evidence.


## Paper, supplement, and code disagreements

Identify the source of each implementation detail: main paper, appendix/supplement, or inspected code. Record the paper version and, when code is consulted, its repository and commit/tag when available. Code is supplementary implementation evidence, not a substitute for reading the paper, and is not required unless the task needs it.

When sources disagree, show each statement with its own locator (paper page/equation/table or code path/function and revision). Explain the effect on understanding or reproduction; leave the conflict unresolved when evidence is insufficient. Do not silently replace a reported paper setting or result with a code default, or describe code behavior as a claim established by the paper. Clearly identify whether a reproduction command follows the paper protocol or a particular implementation.

## Final review

Check consequential claims against source locations, preserve units and uncertainty definitions, and ensure the short summary agrees with the detailed results. Report material omissions beside the affected conclusion. Apply the output-format checks in `SKILL.md` when saving the analysis.
