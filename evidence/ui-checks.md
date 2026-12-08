# UI checks (run against the app)

Date: 2026-12-09. Windows, Python 3.11, app started with `app.py --browser`, default video `4.asf`, default database.
Browser: Claude desktop built-in browser, viewport 1100×690. Video paused at 00:57, loop 1, revision 1.
The editor was always closed with ✕ (cancel). Revision stayed 1 and both lanes kept 5 points after every check.

| # | Check | Result | Code |
|---|---|---|---|
| 1 | "Изменить полосы" opens the editor with lane 1 selected and its 5 points | ✅ | `static/app.js:279-284` |
| 2 | Keyboard: focus the video, arrows move a cross cursor, Enter adds a point (5 → 6) | ✅ | `static/app.js:327-341` |
| 3 | Backspace undoes the last change (6 → 5) | ✅ | `static/app.js:329` |
| 4 | Dragging the top vertex of lane 1 up moves its dashed counting line up (y 236.8 → 218.8 px in the overlay) | ✅ | `static/app.js:127-131` |
| 5 | Moving a vertex that is not the top or bottom one does not move the line: the line is at 55 % of the polygon height | ✅ | `static/app.js:128-130`, `zones.py:123` |
| 6 | "Очистить" removes all points of the selected lane | ✅ | `static/app.js:300` |
| 7 | A lane with 2 points shows "Полоса 1 требует минимум три точки." and disables "Сохранить разметку" | ✅ | `static/app.js:196-199` |
| 8 | ✕ closes the editor without saving: revision unchanged | ✅ | `static/app.js:285` |
| 9 | Filter "Транспорт" hides "Животное" and "Пешеход"; "Все объекты" shows all 7 classes | ✅ | `static/app.js:168`, `engine/detector.py:15-26` |
| 10 | "Последние проезды" shows 8 rows: class, lane, loop, time in the recording | ✅ | `static/app.js:175-178` |

Side observations:

- In the class table "Мотоцикл" and "Велосипед" get the same icon: one rule matches both `cycle` and `мото` (`static/app.js:50`). Cosmetic.
- A misplaced drag on the video adds a new point instead of moving a vertex: only the 12 px circle around a vertex starts a drag (`static/app.js:135, 312-317`).

Screenshots: `docs/img/ui-main.png`, `ui-stats.png`, `ui-stats-all.png`, `ui-editor.png`, `ui-editor-error.png` (800 px wide).
