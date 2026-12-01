# Follow-up and document revision

After an initial `.md` analysis, answer follow-up questions without modifying
the file by default. An end-of-discussion signal closes the conversation; it
does not authorize a file edit. When the user explicitly requests a revision
or asks to incorporate the discussion into the document:

1. Review the full conversation after the original `.md` was written. Extract
   only questions, clarifications, corrections, and explanations that improve
   the reader's understanding of the paper.
2. For details that belong to an existing topic, revise the relevant section
   or table in place. Prefer a precise addition near the statement it explains
   over repeating the entire conversation.
3. For relevant material that does not fit an existing section, add a concise
   follow-up section. Group related points and cite paper locations and
   evidence status when applicable; do not append a compulsory seventh section.
4. Do not add conversational pleasantries, questions that were abandoned, or
   information unrelated to understanding or evaluating the paper. Do not
   silently overwrite a prior claim: if the dialogue exposes an error or a
   disagreement, correct it explicitly and identify the reason and source.
5. Apply the evidence rules in `SKILL.md` to every addition. Discussion text is
   not source evidence. Recheck corrections against the paper or explicitly
   identified supplementary/code source; mark unsupported interpretations.
6. Save to the requested path (or update the original when requested), retain
   the math-delimiter rules, and briefly report what changed.
