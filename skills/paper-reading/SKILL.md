---
name: paper-reading
description: Read attached English research papers and save an evidence-grounded Chinese explanation as a Markdown (.md) file for readers who know basic machine learning but not the paper's domain. Use when the user asks for a full paper summary, method walkthrough, experiment audit, or limitations analysis; do not use for an abstract-only paraphrase or a bibliography-only task.
---

# English Paper Reading

Explain an English research paper in Chinese for a reader who knows basic machine learning but not its domain. Preserve the distinction between what the authors claim, what experiments support, and your interpretation.

## Choose the task

| Request | Scope and reference |
| --- | --- |
| Complete analysis, method walkthrough, or experiment audit | Read [references/full-analysis.md](references/full-analysis.md). Use its STAR and experiment structure only where it serves the paper and question. |
| Focused question or follow-up | Inspect the relevant source evidence and answer directly in the conversation. Do not generate a full review or modify a saved document by default. |
| Explicit request to revise or incorporate discussion into a document | Read [references/document-revision.md](references/document-revision.md); update the requested file in context. |

## Core standard: evidence before fluency

- Read the paper that is actually available. For a full analysis, use the complete PDF, including relevant appendix, supplementary material, tables, figures, and captions. For a focused question, inspect the relevant sections and evidence, and state any resulting coverage limit. Do not treat an abstract or a search snippet as the full paper.
- If the full paper is unavailable or pages are unreadable, state the coverage and request the missing file when it is needed for a full audit. Any interim summary must be labeled as partial.
- Keep the paper's terminology and method names in English when that prevents ambiguity. Explain a technical term in Chinese the first time it appears.
- Separate these statements explicitly:
  - `论文明确陈述` — stated by the authors;
  - `实验直接支持` — supported by a reported comparison, ablation, analysis, or visualization;
  - `作者推测` — a hypothesis or interpretation presented by the authors without direct proof;
  - `基于实验的合理推断` — a cautious inference made from the reported evidence;
  - `未报告/无法核实` — information that the paper or the available file does not provide.
- Attach a locator to important claims and numbers whenever possible: section, equation, figure, table, appendix, or PDF page, for example `（见 Sec. 3.2、Eq. (4)、Table 2）`. Do not invent a locator.
- Never silently complete a missing equation, implementation detail, hyperparameter, dataset split, or statistical test. State what is visible and what is missing. If OCR makes a symbol uncertain, mark it as uncertain and verify it against surrounding text or the rendered page.
- Do not turn related work into a contribution of this paper. Distinguish `本文提出/采用/比较` and list only claims that the paper itself attributes to its contribution.
- Keep paper statements, supplementary evidence, and inspected code behavior attributable to their own source/version. If they disagree, report both and the consequence instead of silently choosing one. Use the detailed reconciliation guidance in the full-analysis reference when needed.
- Quote or transcribe formulas actually given by the paper; define their symbols and cite equation numbers. Do not supply an unreported derivation. Clearly label interpretations inferred from diagrams or pseudocode.
- Keep baselines, proposed methods, ablations, oracles, and qualitative results distinct. Preserve metric units, splits, direction, and uncertainty; do not infer statistical significance from a mean or error bar.

## Deliverable and math syntax

- For a full paper analysis, write the result to a UTF-8 `.md` file. Use the requested path when given; otherwise choose a descriptive paper-based filename in the current task's deliverables directory and link it in the reply. For a narrow follow-up question, answer in the conversation unless the user asks to update or save the document. For multiple papers, use separate files unless the user requests a combined review.
- Use `$...$` for inline mathematics, such as `$\mathcal{L}_{\mathrm{total}}$`, and `$$...$$` for display mathematics, with each `$$` on its own line. Do not use `\(...\)` or `\[...\]` as math delimiters anywhere in the delivered Markdown.
- Keep display equations outside Markdown tables and code fences so Markdown math renderers can interpret them. Keep the paper's own equation numbering in the surrounding text when relevant.
- When bold Markdown is adjacent to Chinese prose, leave one ASCII space outside each adjacent `**` boundary. Write `这是 **online TTA** 方法`, not `这是**online TTA**方法` or `**online TTA**是`; do not add spaces inside the bold markers.

## Completion check

Verify material claims and numbers against their locators, put uncertainty next to the affected claim, and distinguish unavailable evidence from inapplicable details. For saved Markdown, check math delimiters and spacing around bold Chinese prose. Report the saved file when applicable; a follow-up alone does not authorize a file revision.
