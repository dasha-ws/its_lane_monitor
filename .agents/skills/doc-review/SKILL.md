---
name: doc-review
description: Independent read-only review of an ITS Lane Monitor («Поток») spec or documentation file against the code and the evidence/ folder. Use in a session where the document was NOT written. Returns findings with file:line proof and a verdict PASS, FAIL or NOT VERIFIED. Never edits any file.
---

# doc-review

## Rules

- Run this review in a session where the reviewed document was not created or edited. In Claude Code, use the `doc-reviewer` subagent. In Codex or Cursor, open a new chat and invoke this skill.
- Do not edit, create or delete files. Report only. A suggested fix is text in the report.
- Read `AGENTS.md` and the documents under review from disk with the Read tool; do not rely on copies in your context.
- If `AGENTS.md` exists, apply its rules too. If it conflicts with this file, report the conflict. Also read from disk and apply the mandatory sections of `PROCESS.md` that the task needs: "Interface wording" when checking terminology; "After a change" and "Running checks" when checking a docs update.
- Write the report in the language of the request.

## Sources of truth, strongest first

1. Code: `*.py`, `engine/`, `static/`. A spec of current behaviour must describe the code as it is. If the code looks like a bug, the document must still describe it and raise a question in `review-questions.md`.
2. `evidence/`: saved results of runs (`evidence/api/*.txt`, `evidence/ui-checks.md`).
3. `specs/lane-counting/spec.md`, for documents derived from it.
4. `README.original.md` (the app's own README; `README.md` is an overview of the task result, not a source) and comments in code: weakest, check against the code.

## What to check

1. **Facts.** Open every cited `file:line` and confirm it says what the document claims. A wrong line, a wrong value or a claim without a source is a finding.
2. **Invented behaviour.** Any feature, parameter, limit or message that is not in the code is a blocking finding.
3. **Marks.** ✅ is valid only for a statement that is visible in the cited evidence file, and the method must be named if it is weaker than the user action (events instead of a mouse, API instead of UI, API response instead of database content). Anything else under ✅ must be 📖. Every ❓ must point to an existing question in `review-questions.md`.
4. **Silent fixes.** Odd behaviour described as intended, smoothed over or "corrected" in the text, without a question in `review-questions.md`.
5. **AC comments.** Every `<!-- AC-xx -->` must point to an existing criterion in `specs/lane-counting/spec.md`, and the text next to it must match that criterion. `<!-- evidence/api/NN -->` and `<!-- source: … -->` comments are allowed too, as in `AGENTS.md`. A statement in `docs/` with no spec criterion, code, `evidence/` or named outside source behind it (for example "per the task statement") is a finding.
6. **Docs update after a change.** If the request is a docs update after a code or spec change, check the three conditions in full in `PROCESS.md`, section "After a change", subsection "Three checks before updating docs", and that every existing language version is updated.
7. **Scope.** Check completeness only against the scope given in the request.
8. **Wording.** Report only if it changes meaning or misleads the reader.

## Severity and verdict

- **Blocking:** wrong fact, invented behaviour, overstated ✅, broken reference, silent fix.
- **Non-blocking:** unclear wording, missing but findable reference, minor inconsistency.
- **Cannot check without running a command** (git, the application, a script): not a finding. List it under NOT VERIFIED with what is needed to check it, for example "run `git log` to confirm commit `859b284`". Do not conclude that a fact is false because you could not check it.
- **PASS:** no blocking findings. **FAIL:** at least one blocking finding. **NOT VERIFIED:** a needed check was impossible (file missing, needs a run). Name what was not verified.

## Report format

1. Verdict and one sentence why.
2. Findings table: `#`, severity, place in the document (section or criterion), claim, proof (`file:line` and a short quote), what is wrong, suggested fix.
3. Not checked: what you did not open or could not verify, and why.

A finding without proof from code or evidence is not a finding. Say which files you opened.
