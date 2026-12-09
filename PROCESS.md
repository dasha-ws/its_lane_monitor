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

- Update the `<!-- AC-xx -->` places of the changed criteria and every `<!-- file:lines -->` that points to changed code; recount line numbers in every doc that cites the changed code.
- Update all language versions at once: `docs/user-guide.md`, `docs/user-guide.en.md`, `docs/api.md` and every `.pt.md` and `.ar.md` file. Translations keep the source's comments. Take terms from the glossary in `AGENTS.md`; if one is missing, add it to the glossary first.
- If a language file does not exist yet, do not create it unless the user asks.
- When a developer answers a question in `review-questions.md`, change its ❓ in the spec to ✅ or 📖, then update the docs with the same three checks in `AGENTS.md`, "Updating docs after a change".
