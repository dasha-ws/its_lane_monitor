# PROCESS.md · how to reproduce the documentation work

## Running checks

Run all commands from the repository root: `--data-dir`, `-Out` and other paths are relative to the current folder.

Do not change `tools/` or application code. Record the result of every check, with its method, in `evidence/` as described below.

Python means Python 3.11 with the app dependencies installed (`py -3.11 -m pip install -r requirements.txt`, see `README.md`). On this machine they are in `.venv`, so the commands use `.venv\Scripts\python.exe`.

### API

```powershell
.venv\Scripts\python.exe tools\api_probe.py --spawn
```

- `--spawn` starts a separate app instance on port 8770 (`--port` changes it) with a fresh `data-test/` folder, runs the probe and stops the instance (`tools/api_probe.py:61-92`). The working `data/` folder is not touched.
- The script deletes `evidence/api/` and writes it again: one file per case plus `summary.md` (`tools/api_probe.py:97`). After a run, recheck every ✅ and every `evidence/api/NN` reference in the spec and in `docs/`; the numbers follow the order of cases in the script.
- Do not use `tools/run_api_probe.cmd` from an agent: it ends with `pause` and waits for a key press.

### UI

```powershell
.venv\Scripts\python.exe app.py --browser --port 8771 --data-dir data-ui
```

- The flags `--port`, `--data-dir` and `--browser` (opens the monitoring page) are from `app.py:78-82`.
- Do not use the working `data/` folder: saving a changed layout creates a new revision, and the counts for it start from zero.
- Delete `data-ui/` before a run, so that the first revision is clean, and check that nothing listens on port 8771: otherwise `--browser` only opens the old instance (`app.py:87-93`).
- Record each check in `evidence/ui-checks.md` with its method: click, key, script on the page or screenshot inspection.

### Screenshots

Retake screenshots only if the UI changed. Keep the file names in `docs/img/`.

```powershell
powershell -ExecutionPolicy Bypass -File tools\capture_window.ps1 -Out docs\img\ui-main.png
```

The script saves a PNG of the whole visible window whose title contains «Поток» (`-Title` changes the text, `-Delay` the wait in seconds before the capture). Method not recorded: crop new captures to the page area and resize them to 800 px wide, like the existing PNGs.

## After a change

These steps are mandatory; `AGENTS.md`, "Updating docs after a change", gives only a summary.

### Three checks before updating docs

Find the changed criteria with `git diff <base> -- specs/lane-counting/spec.md`, where `<base>` is the last commit that changed the docs text (`git log -1 -- "docs/*.md"`), or the commit the user names. Update docs only if all three checks pass:

1. The spec change is approved: merged into `main` or confirmed in writing by the product owner. A commit made by the documenting agent is not an approval. If unclear, ask the user. Behaviour changed but the spec did not: stop and ask, it may be a bug. Code changed, behaviour the same (refactoring): only recount the `<!-- file:lines -->` comments.
2. The code matches the new spec. If not: stop, mark the doubtful statement ❓ in the spec without editing the approved text and add the question to `review-questions.md`; no docs update.
3. The behaviour is confirmed: ✅ by a run, or 📖 read in the code (enough for docs).

### Updating the docs

Then update the docs as below; do the same when a developer answers a question:

- Update the `<!-- AC-xx -->` places of the changed criteria and every `<!-- file:lines -->` that points to changed code; recount line numbers in every doc that cites the changed code.
- Update all language versions at once: `docs/user-guide.md`, `docs/user-guide.en.md`, `docs/api.md` and every `.pt.md` and `.ar.md` file. Translations keep the source's comments. Take terms from the glossary in `AGENTS.md`; if one is missing, add it to the glossary first.
- If a language file does not exist yet, do not create it unless the user asks.
- When a developer answers a question in `review-questions.md`, change its ❓ in the spec to ✅ or 📖, then update the docs with the same three checks above.

## Interface wording

This section is mandatory; it completes the glossary in `AGENTS.md`.

UI texts and API errors say: зона = полоса («Зона не задана» → "Lane not set"); контур, граница полосы = the lane's outline, not the lane; точки and вершины both = vertex; пунктирная линия = counting line; версия разметки (API error only) = revision; Транспорт = vehicle (ТС); Статистика is the UI word for statistics, «Учёт транспорта» is the counts panel; подсчёт = the counting process, a new layout starts a new one. «Ревизия», «контрольная линия» and «трек» do not appear in the UI. In the Russian user guide use the UI words; use glossary terms in the spec and in English text.
