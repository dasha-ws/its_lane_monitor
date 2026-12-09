# AGENTS.md · documentation agent for ITS Lane Monitor («Поток»)

Rules for any agent (Claude Code, Codex, Cursor) that writes specs and docs here. Do not change application code.

## Sources of truth

- Current behaviour: the code is the truth; if it looks like a bug, describe it and add a question to `review-questions.md`.
- Future changes (spec-driven development, SDD): the spec is the truth; code and docs follow the approved spec.
- For current behaviour, strongest first: code (`*.py`, `engine/`, `static/`) → `evidence/api/` and `evidence/ui-checks.md` → `specs/lane-counting/spec.md` → `README.original.md` (the app's own README; `README.md` is an overview of the task result, not a source) and comments. Session logs and `evidence/agent-mistakes.md` are hints, not sources.
- Write user documentation from the spec; use the code and `evidence/` to verify facts and to cover topics outside its scope. If sources disagree, follow the current-behaviour and future-change rules above.
- Every statement in `docs/` rests on a spec criterion, the code, `evidence/api/` or `evidence/ui-checks.md`, or a named outside source: mark it `<!-- AC-05 -->`, `<!-- app.py:78-82 -->`, `<!-- evidence/api/04 -->` or, for an outside source, `<!-- source: task statement -->`.

## Marking statements

- ✅ verified by a run, result in `evidence/api/` or `evidence/ui-checks.md`, with the method if weaker than the user action. Put ✅ only on a specific statement, not on a whole section.
- 📖 read in the code, or not visible in the evidence file; if a command would check it, name it.
- ❓ needs a developer answer; give the question number from `review-questions.md`.

PASS, FAIL and NOT VERIFIED are review verdicts, not marks.

## Updating docs after a change

Update docs only if all three checks pass: the spec change is approved, the code matches the new spec, and the behaviour is confirmed (✅ or 📖). Before any update, read and follow `PROCESS.md`, "After a change" (finding the changed criteria, the full checks, when to stop and ask, the update steps) and "Running checks". These rules are mandatory. Do not change `tools/` or application code.

## Writing rules

- Describe only what is in the code.
- Cite code as `file:lines` from the repository root.
- Short sentences, one fact each: Russian in informational style, English in plain English with British spelling (behaviour, colour).
- `docs/user-guide.md` is Russian; `docs/user-guide.en.md` and `docs/api.md` are English; translations add a suffix: `.pt.md`, `.ar.md`.
- Screenshots: `docs/img/`, taken from a run, shared by all languages; the text explains the Russian labels.
- No visible ✅, 📖 or ❓ in `docs/`; describe behaviour from open questions as observed, without advice that answers the developers.

## Glossary RU → EN

| RU | EN | RU | EN |
|---|---|---|---|
| полоса | lane (`zones[]`) | проезд | passage |
| разметка (полос) | lane layout | цикл | loop (`loop`) |
| ревизия | revision (`revision`) | запуск | run (DB column `run_id`, not in the API) |
| вершина | vertex (`points[]`) | класс объекта | object class (`class_id`) |
| контрольная линия | counting line | ТС (транспортное средство) | vehicle (`vehicle: true`) |
| трек | track (`track_id`) | статистика | statistics (`stats`) |
| редактор разметки | layout editor | | |

UI words that differ from these terms, and where to use each: `PROCESS.md`, "Interface wording" (mandatory).

## Do not translate

- Product names. In English text: ITS Lane Monitor («Поток»).
- JSON fields, API paths (`/api/state`, `/api/zones`), CLI flags (`--video`…), class ids (`car`…), file names and paths.
- UI labels, class and lane names from the server (`classes[].name`, `zones[].name`; lane names: question 6) and API error texts (questions 7 and 17): quote in Russian with a translation in parentheses: **Сохранить разметку** (Save layout).

## Review

- After creating or editing a document, run the `doc-review` skill (`.agents/skills/doc-review/SKILL.md`) in a session where the document was not written: Claude Code — the `doc-reviewer` subagent; Codex, Cursor — a new chat with the skill.
- A new fact, reference or mark needs a new review. A wording-only edit, which changes no number, name, condition or mark, does not.
- Notes from earlier sessions, status snapshots and reviewer findings are hints: check them by code or command first.
- Check generalisations ("usually", "only if") and every word of a claim ("1–2", "up to 8") on concrete cases.
- All agent mistakes so far: `evidence/agent-mistakes.md`.
