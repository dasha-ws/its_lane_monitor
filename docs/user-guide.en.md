# How to count vehicles in your own video

ITS Lane Monitor («Поток») plays a video in a loop, detects objects inside the marked lanes and counts passages across the dashed counting line of each lane. <!-- AC-08 --> <!-- AC-10 --> <!-- AC-12 -->

![Main screen: video with two lanes and the «Учёт транспорта» (Vehicle count) panel](img/ui-main.png)

*Main screen of ITS Lane Monitor: the video with marked lanes and, on the right, the **Учёт транспорта** (Vehicle count) panel.*

## 1. Starting the app

You need Windows x64 and Python 3.11. <!-- README.original.md:11 -->

1. Open PowerShell in the app folder.
2. Install the dependencies:

   ```powershell
   py -3.11 -m pip install -r requirements.txt
   ```
   <!-- README.original.md:14 -->

3. Start the app:

   ```powershell
   py -3.11 app.py --browser
   ```
   <!-- README.original.md:15 -->

The `--browser` flag opens the monitoring page in the browser. <!-- app.py:82 --> <!-- app.py:106-107 --> The page address is `http://127.0.0.1:8765`. <!-- app.py:81 --> <!-- app.py:86 --> If ITS Lane Monitor is already running on this port, the command with `--browser` only opens its page, and `--video` and `--data-dir` are not applied. <!-- app.py:87-93 --> First stop the earlier instance (Ctrl+C) or set another port with the `--port` flag. <!-- app.py:81 --> If another program uses the port, the app reports it. <!-- app.py:101-103 -->

While the model is loading, the top right corner shows **Загрузка модели** (Loading model). When the video is playing, it shows **Система онлайн** (System online). <!-- static/app.js:204 -->

To stop the app, press Ctrl+C in the PowerShell window. <!-- app.py:104 -->

## 2. Your own video

Without flags, the app shows the demo video `assets/4.asf`. <!-- app.py:78 --> You can set your own video only at start-up. You cannot upload it from the page. <!-- app.py:23-73 -->

If you do not need the lanes and counts of the demo video, set a new data folder:

```powershell
py -3.11 app.py --browser --video "<path to video>" --data-dir "<new folder>"
```
<!-- app.py:78 --> <!-- app.py:80 -->

How the data folder works:

- The lane layout and the counts are stored in the file `traffic.sqlite3` in the data folder. By default, this is the `data` folder next to `app.py`. <!-- app.py:80 --> <!-- app.py:97 -->
- If the folder already has this file with a layout, the app takes the last saved layout from it, whatever video it was made for. <!-- AC-07 --> <!-- storage.py:44-45 --> <!-- app.py:96 --> If you have already run the demo video with the default folder, your video gets its lanes, and counting on them starts at once. <!-- AC-07 --> Earlier passages also stay in the counts while the layout does not change. <!-- AC-14 --> <!-- storage.py:98-111 -->
- If there is no such file yet, your video gets an empty layout: you need to mark the lanes. <!-- AC-07 --> <!-- app.py:96-97 -->
- The counts add up over all runs with the same data folder while the layout does not change. <!-- AC-14 -->

If the file does not open, the page shows the message «Не удалось открыть видео …» (Could not open the video …), and the corner shows **Ошибка обработки** (Processing error). <!-- monitor.py:148-150 --> <!-- monitor.py:221 --> <!-- static/app.js:204 --> <!-- static/app.js:208 -->

## 3. Marking lanes

![Layout editor: «Полоса 1» (Lane 1) is selected and has 5 vertices](img/ui-editor.png)

*The **Разметка полос** (Lane layout) editor. **Полоса 1** (Lane 1) is selected, and its vertices are visible on the video.*

The editor button becomes available when the video has loaded. <!-- static/app.js:210 -->

1. To mark lanes on a still frame, press the pause button under the video, with the tooltip **Приостановить видео** (Pause video). The top right corner shows **На паузе** (Paused). While the video is paused, frames are not processed and passages are not counted. <!-- static/index.html:37 --> <!-- static/app.js:204 --> <!-- monitor.py:171 -->
2. Press **Разметить полосы** (Mark lanes). If lanes already exist, the button is called **Изменить полосы** (Edit lanes). <!-- static/app.js:211 --> <!-- AC-05 -->
3. Select the **Полоса 1** (Lane 1) or **Полоса 2** (Lane 2) tab. There are at most two lanes. <!-- AC-05 --> <!-- zones.py:83 -->
4. Place vertices along the outline of the lane:
   - a click on the video adds a vertex to the end of the outline; <!-- AC-05 -->
   - you can drag a vertex with the mouse: grab it within 12 px; <!-- AC-05 -->
   - with the keyboard: move the focus to the video, for example with the Tab key; the arrow keys move the crosshair by 0.5% of the frame, with Shift by 5%, and Enter places a vertex. <!-- AC-05 --> <!-- static/app.js:333-338 -->
5. **Назад** (Back) or Backspace undoes the last change to the selected lane. Backspace works only when the focus is on the video. <!-- static/app.js:327-329 --> **Очистить** (Clear) removes all vertices of the selected lane. <!-- AC-05 -->
6. Press **Сохранить разметку** (Save layout). The ✕ cross closes the editor without saving. <!-- AC-05 --> <!-- AC-06 -->
7. To resume playback, press the same button, now with the tooltip **Продолжить видео** (Resume video). <!-- static/app.js:213 -->

Lane requirements:

- 3 to 64 vertices; <!-- AC-01 --> <!-- zones.py:98 -->
- no repeated vertices: pressing Enter twice without moving the crosshair places a repeated vertex; <!-- AC-02 --> <!-- static/app.js:334 -->
- the outline has an area greater than zero: a lane of three vertices on one straight line does not work; <!-- AC-02 -->
- the outline does not cross itself and does not run along the same segment twice; <!-- AC-02 -->
- lanes do not overlap each other; a shared border is allowed. <!-- AC-03 -->

A lane without vertices is removed from the layout on saving. <!-- AC-06 --> If a lane has one or two vertices, **Сохранить разметку** (Save layout) is unavailable, and the editor says «Полоса N требует минимум три точки.» (Lane N needs at least three vertices.) <!-- AC-06 --> The editor shows other errors after you press **Сохранить разметку** (Save layout): the server text comes after «Не удалось выполнить операцию.» (The operation failed.), for example «Не удалось выполнить операцию. Граница полосы пересекает саму себя.» (The operation failed. The lane outline crosses itself.) <!-- static/app.js:254 --> <!-- static/app.js:197 --> <!-- AC-01 --> <!-- AC-02 --> <!-- AC-03 -->

![Error in the editor: «Полоса 1» (Lane 1) has two vertices](img/ui-editor-error.png)

*Two vertices on **Полоса 1** (Lane 1): the **Сохранить разметку** (Save layout) button is unavailable.*

What happens to the counts after saving:

- **A changed layout** starts a new count: counting starts from zero, and earlier passages are no longer shown. The hint «Изменение разметки начнёт новый подсчёт.» (Changing the layout will start a new count.) reminds you of this. <!-- AC-13 --> <!-- AC-06 --> <!-- evidence/api/03 -->
- **The same layout** (the same lanes, names and vertices in the same order) does not reset the counts. <!-- AC-13 --> <!-- evidence/api/02 --> <!-- storage.py:81 -->
- **A return to an earlier layout** also starts a new count: the earlier counts do not come back. <!-- AC-13 --> <!-- evidence/api/28 -->

If the layout was changed in another window, the editor shows «Разметку изменили в другом окне. Закройте редактор и откройте его снова.» (The layout was changed in another window. Close the editor and open it again.) <!-- AC-06 -->

## 4. Reading the statistics

The page updates the data about once a second. <!-- AC-15 --> <!-- static/app.js:241 -->

### When a passage is counted

Each lane has a dashed counting line. It is horizontal and runs at 55% of the lane height. You cannot move it. <!-- AC-09 -->

The app uses the midpoint of the bottom edge of an object's bounding box to determine its lane. <!-- AC-08 --> A passage is counted when this point crosses the counting line inside the lane, in either direction. <!-- AC-10 --> The same tracked object is counted at most once. <!-- AC-11 --> An object first seen already past the line is not counted. <!-- AC-10 -->

### Loop

The video plays in a loop. The loop number is shown under the video: **Цикл 1** (Loop 1), **Цикл 2** (Loop 2) and so on. <!-- AC-12 --> <!-- static/app.js:217 --> In each loop, the same vehicles are counted again. <!-- AC-12 -->

### The «Учёт транспорта» (Vehicle count) panel

- **Всего проездов ТС** (Total vehicle passages): vehicle passages in both lanes. Pedestrians and animals are not included. <!-- AC-15 -->
- **Полоса 1** (Lane 1), **Полоса 2** (Lane 2): vehicle passages in the lane and its share in per cent. If the lane is marked but there are no vehicle passages yet in either lane, it says **Зона задана** (Lane set) instead of the percentage. <!-- static/app.js:154-160 --> If the lane is not marked, it says **Зона не задана** (Lane not set). <!-- AC-15 --> <!-- static/app.js:160 -->
- **Чаще всего проезжали** (Most frequent): up to three kinds of vehicle with the highest counts. <!-- AC-15 -->

### The «Статистика по классам» (Statistics by class) table

Passages for each object class: by lane and **Всего** (Total). <!-- AC-15 --> <!-- static/index.html:72 --> The list at the top right of the table switches the classes:

- **Транспорт** (Vehicles): **Легковой автомобиль** (Car), **Грузовик** (Truck), **Автобус** (Bus), **Мотоцикл** (Motorcycle), **Велосипед** (Bicycle); <!-- AC-15 -->
- **Все объекты** (All objects): the same, plus **Пешеход** (Pedestrian) and **Животное** (Animal). <!-- AC-15 -->

The classes in **Транспорт** (Vehicles) are set by the vehicle flag of each class, not by a fixed list. If the database was created by an earlier version of the app, the list can also show other classes, for example **Микроавтобус** (Minibus). <!-- static/app.js:168 --> <!-- monitor.py:102-103 --> <!-- engine/detector.py:28-39 -->

![The «Статистика по классам» (Statistics by class) table with the «Транспорт» (Vehicles) filter and the «Последние проезды» (Recent passages) panel](img/ui-stats.png)

*The **Транспорт** (Vehicles) filter: five kinds of vehicle. On the right: **Последние проезды** (Recent passages).*

### The «Последние проезды» (Recent passages) panel

Up to eight latest passages. Each row shows the class, the lane, the loop and the time in the video. <!-- AC-15 -->

## 5. Limitations

- At most two lanes. <!-- AC-01 --> <!-- zones.py:83 -->
- The direction of travel is not taken into account: a passage in the opposite direction is counted too. <!-- AC-10 -->
- The counting line is always horizontal. <!-- AC-09 -->
- Each lane counts objects separately: a car that changes from one lane to the other can be counted in both. <!-- AC-10 --> <!-- AC-11 --> <!-- monitor.py:41-46 -->
- The counts add up over all loops of the video and all runs with the same data folder while the layout does not change. <!-- AC-12 --> <!-- AC-14 -->
- Only cars, trucks, buses, motorcycles, bicycles, pedestrians and animals are detected. <!-- engine/detector.py:11-14 -->
- You can set your own video only with the `--video` flag at start-up. <!-- app.py:78 --> <!-- app.py:23-73 -->
- The page opens only on this computer: the app listens on the address 127.0.0.1. <!-- app.py:101 --> <!-- app.py:27 -->
- The interface is in Russian only. <!-- static/index.html:2 --> <!-- static/app.js:35 -->
