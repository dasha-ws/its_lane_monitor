# ITS Lane Monitor («Поток») local API

This reference covers two endpoints of the local API: `GET /api/state` and `PUT /api/zones`.

## Connection

- Base URL: `http://127.0.0.1:8765`. The `--port` flag changes the port. <!-- app.py:81 --> <!-- app.py:86 -->
- The server listens on `127.0.0.1` only. <!-- app.py:101 -->
- The `Host` header must be `127.0.0.1` or `localhost`. Any other host gets `400` as an HTML page. <!-- app.py:27 --> <!-- evidence/api/25 -->
- There is no authentication. <!-- app.py:23-73 -->

## Error texts

Error texts are in Russian; this reference gives a translation in parentheses. <!-- AC-04 -->

## GET /api/state

Returns the state of video processing, the current lane layout and the statistics for it. <!-- app.py:37-39 --> <!-- monitor.py:99-105 -->

### Request

No parameters, no body.

### Response

`200`, `application/json`. <!-- evidence/api/01 -->

| Field | Type | Meaning |
|---|---|---|
| `status` | string | `"loading"` until the first frame is processed, then `"ready"`; `"error"` if processing has stopped. <!-- monitor.py:94 --> <!-- monitor.py:208 --> <!-- monitor.py:221 --> |
| `error` | string or `null` | Text of the processing error; `null` while there is none. <!-- monitor.py:94 --> <!-- monitor.py:221 --> |
| `paused` | boolean | `true` if the video is paused. <!-- monitor.py:94 --> <!-- monitor.py:121 --> |
| `video` | string | File name of the video. <!-- monitor.py:95 --> |
| `width`, `height` | integer | Frame size of the video, in pixels. <!-- monitor.py:159-162 --> |
| `source_fps` | number | Frame rate of the video file; 15 if the file does not report one. <!-- monitor.py:158 --> |
| `duration` | number | Length of the video in seconds: frame count divided by `source_fps`. <!-- monitor.py:162-163 --> |
| `loop` | integer | Number of the current pass through the video file, from 1. <!-- AC-12 --> <!-- monitor.py:165 --> <!-- monitor.py:183 --> |
| `frame` | integer | Number of frames processed in the current loop. <!-- monitor.py:198-199 --> <!-- monitor.py:208 --> |
| `video_time` | number | Position of the last processed frame in the video, in seconds. <!-- monitor.py:198 --> <!-- monitor.py:208 --> |
| `fps` | number | Processing speed in frames per second, updated about once a second. <!-- monitor.py:209-213 --> |
| `revision` | integer | Revision of the current lane layout. Send it back in `PUT /api/zones`. <!-- monitor.py:104 --> <!-- AC-04 --> |
| `zones` | array | Current lane layout, in the format of the `PUT /api/zones` body. <!-- monitor.py:104 --> <!-- AC-01 --> |
| `detector` | string | Detector model name: `"YOLOX-Tiny"`. <!-- engine/detector.py:10 --> <!-- monitor.py:105 --> |
| `classes` | array | Object classes: `id`, `name` (Russian), `vehicle` (`true` for vehicles). <!-- engine/detector.py:15-26 --> |
| `stats` | object | Passages of the current revision: `{"<lane id>": {"<class id>": count}}`. All runs and all loops are added up. <!-- AC-14 --> |
| `recent` | array | Up to 20 latest passages of the current revision, newest first. <!-- AC-14 --> |

`classes` always lists the seven current classes. Older databases may add other classes. <!-- monitor.py:102-103 --> <!-- engine/detector.py:28-39 -->

Fields of a `recent` item:

| Field | Type | Meaning |
|---|---|---|
| `lane_id` | string | Lane id, `"1"` or `"2"`. <!-- storage.py:34 --> <!-- AC-01 --> |
| `track_id` | integer | Track id given by the tracker of the lane. <!-- storage.py:35 --> <!-- AC-11 --> |
| `class_id` | string | Class id, one of `classes[].id`. <!-- storage.py:36 --> <!-- AC-11 --> |
| `video_time` | number | Position in the video at the passage, in seconds. <!-- AC-11 --> |
| `loop` | integer | Loop in which the passage was counted. <!-- AC-11 --> |
| `recorded_at` | string | Time the passage was saved, UTC, ISO 8601. <!-- storage.py:38 --> |

### Example

Response after the first passage was counted, from a test run. <!-- evidence/api/01 -->

```http
GET /api/state
```

```json
{
  "classes": [
    {"id": "car", "name": "Легковой автомобиль", "vehicle": true},
    {"id": "truck", "name": "Грузовик", "vehicle": true},
    {"id": "bus", "name": "Автобус", "vehicle": true},
    {"id": "motorcycle", "name": "Мотоцикл", "vehicle": true},
    {"id": "bicycle", "name": "Велосипед", "vehicle": true},
    {"id": "pedestrian", "name": "Пешеход", "vehicle": false},
    {"id": "animal", "name": "Животное", "vehicle": false}
  ],
  "detector": "YOLOX-Tiny",
  "duration": 121.2,
  "error": null,
  "fps": 12.6,
  "frame": 17,
  "height": 720,
  "loop": 1,
  "paused": false,
  "recent": [
    {
      "class_id": "car",
      "lane_id": "2",
      "loop": 1,
      "recorded_at": "2026-12-08T22:08:19.410Z",
      "track_id": 5,
      "video_time": 0.4666666666666667
    }
  ],
  "revision": 1,
  "source_fps": 15.0,
  "stats": {
    "2": {"car": 1}
  },
  "status": "ready",
  "video": "4.asf",
  "video_time": 1.0666666666666667,
  "width": 1280,
  "zones": [
    {
      "id": "1",
      "name": "Полоса 1",
      "points": [[0.27, 0.31], [0.395, 0.31], [0.625, 0.98], [0.25, 0.98], [0.226, 0.62]]
    },
    {
      "id": "2",
      "name": "Полоса 2",
      "points": [[0.395, 0.31], [0.63, 0.31], [1.0, 0.84], [1.0, 0.98], [0.625, 0.98]]
    }
  ]
}
```

## PUT /api/zones

Saves a new lane layout. <!-- app.py:52-63 -->

### Request

- Header `Content-Type: application/json` is required. <!-- AC-04 --> <!-- evidence/api/23 -->
- The body is at most 64 KB. <!-- app.py:27 --> <!-- evidence/api/24 -->

| Field | Type | Rules |
|---|---|---|
| `revision` | integer | The `revision` you edited, from `GET /api/state`. Strings, booleans and `2.0` are rejected. <!-- AC-04 --> <!-- evidence/api/06 --> <!-- evidence/api/07 --> <!-- app.py:55-56 --> |
| `zones` | array | Required. 0 to 2 lanes. <!-- AC-01 --> <!-- AC-16 --> <!-- evidence/api/08 --> <!-- zones.py:83-84 --> |

The server reads only `revision` and `zones`. <!-- app.py:54-58 -->

Fields of a lane:

| Field | Type | Rules |
|---|---|---|
| `id` | string | `"1"` or `"2"`; the two lanes must have different ids. <!-- AC-01 --> <!-- evidence/api/10 --> <!-- evidence/api/11 --> <!-- evidence/api/12 --> |
| `name` | string | 1 to 64 characters after trimming spaces. <!-- AC-01 --> <!-- evidence/api/13 --> <!-- evidence/api/14 --> |
| `points` | array | 3 to 64 vertices. Each vertex is `[x, y]`, two numbers from 0 to 1, as fractions of the frame width and height. <!-- AC-01 --> <!-- zones.py:98-105 --> <!-- zones.py:117 --> |

Shape rules: <!-- AC-02 --> <!-- AC-03 -->

- a lane has no repeated vertices;
- its outline has a non-zero area, does not cross itself and does not run along the same segment twice;
- the areas of two lanes do not overlap; a shared border or vertex is allowed.

The server normalises the layout before saving: it sorts lanes by `id`, trims names, converts coordinates to floats and drops other lane fields. <!-- AC-01 --> <!-- zones.py:105-110 -->

### Effect on revision and statistics

| Saved layout | Revision | Statistics |
|---|---|---|
| Same as the current one | Stays R <!-- evidence/api/02 --> | Kept <!-- evidence/api/02 --> |
| Changed | R + 1 <!-- evidence/api/03 --> | Start from zero <!-- evidence/api/03 --> |
| Same as an earlier revision, not the current one | R + 1 <!-- evidence/api/28 --> | Start from zero; the earlier counts do not return <!-- evidence/api/28 --> |
| Empty, `zones: []` | R + 1; stays R if the layout is already empty <!-- evidence/api/27 --> <!-- storage.py:81-82 --> | Counting stops: there are no lanes <!-- AC-16 --> |

<!-- AC-13 --> <!-- AC-16 -->

Passages of earlier revisions stay in the database but are no longer returned. <!-- AC-13 --> <!-- storage.py:83 --> The same vertices in a different order make a changed layout. <!-- AC-13 --> <!-- storage.py:81 -->

### Response

`200` with the full state, the same as `GET /api/state`. <!-- AC-13 --> <!-- app.py:63 -->

The request does not wait for the video to reach a new frame. The state is built when the request is handled. <!-- app.py:58-63 --> `revision`, `zones` and `stats` already describe the new layout. <!-- monitor.py:107-117 --> <!-- monitor.py:99-105 --> <!-- evidence/api/03 --> `frame`, `video_time`, `fps` and `loop` keep the values of the last processed frame. <!-- monitor.py:208-212 --> <!-- evidence/api/01 --> <!-- evidence/api/03 --> The video worker takes the new layout when it starts its next frame. <!-- monitor.py:174 --> <!-- monitor.py:185-186 --> A frame that was already being processed under the old revision is not counted. <!-- monitor.py:201-202 -->

### Example: changed layout

The first vertex of lane 1 moved from `0.27` to `0.28`. Revision 1 becomes 2, and `stats` and `recent` are empty. <!-- evidence/api/03 -->

```http
PUT /api/zones
Content-Type: application/json

{
  "revision": 1,
  "zones": [
    {
      "id": "1",
      "name": "Полоса 1",
      "points": [[0.28, 0.31], [0.395, 0.31], [0.625, 0.98], [0.25, 0.98], [0.226, 0.62]]
    },
    {
      "id": "2",
      "name": "Полоса 2",
      "points": [[0.395, 0.31], [0.63, 0.31], [1.0, 0.84], [1.0, 0.98], [0.625, 0.98]]
    }
  ]
}
```

```json
{
  "classes": [
    {"id": "car", "name": "Легковой автомобиль", "vehicle": true},
    {"id": "truck", "name": "Грузовик", "vehicle": true},
    {"id": "bus", "name": "Автобус", "vehicle": true},
    {"id": "motorcycle", "name": "Мотоцикл", "vehicle": true},
    {"id": "bicycle", "name": "Велосипед", "vehicle": true},
    {"id": "pedestrian", "name": "Пешеход", "vehicle": false},
    {"id": "animal", "name": "Животное", "vehicle": false}
  ],
  "detector": "YOLOX-Tiny",
  "duration": 121.2,
  "error": null,
  "fps": 12.6,
  "frame": 17,
  "height": 720,
  "loop": 1,
  "paused": false,
  "recent": [],
  "revision": 2,
  "source_fps": 15.0,
  "stats": {},
  "status": "ready",
  "video": "4.asf",
  "video_time": 1.0666666666666667,
  "width": 1280,
  "zones": [
    {
      "id": "1",
      "name": "Полоса 1",
      "points": [[0.28, 0.31], [0.395, 0.31], [0.625, 0.98], [0.25, 0.98], [0.226, 0.62]]
    },
    {
      "id": "2",
      "name": "Полоса 2",
      "points": [[0.395, 0.31], [0.63, 0.31], [1.0, 0.84], [1.0, 0.98], [0.625, 0.98]]
    }
  ]
}
```

### Example: old revision

The request sends `revision: 1` after the layout became revision 2. <!-- evidence/api/04 -->

```http
HTTP 409
Content-Type: application/json

{
  "error": "Разметка уже изменилась. Обновите страницу."
}
```

## Errors

JSON errors have one field, `error`. <!-- app.py:56 --> <!-- app.py:60 --> <!-- app.py:62 -->

| Code | Format | When | Text of `error` |
|---|---|---|---|
| `400` | JSON | Body is not JSON (see Request), no `revision` or it is not an integer | «Укажите версию редактируемой разметки.» (Specify the revision of the layout you are editing.) <!-- evidence/api/05 --> <!-- evidence/api/22 --> <!-- evidence/api/23 --> |
| `400` | JSON | `zones` is not a list or has more than two lanes | «Передайте список максимум из двух полос.» (Send a list of at most two lanes.) <!-- evidence/api/08 --> <!-- evidence/api/09 --> |
| `400` | JSON | Lane `id` is not `"1"` or `"2"` | «Номер полосы должен быть строкой «1» или «2».» (The lane number must be the string "1" or "2".) <!-- evidence/api/10 --> <!-- evidence/api/11 --> |
| `400` | JSON | Two lanes with the same `id` | «Номера полос должны отличаться.» (Lane numbers must differ.) <!-- evidence/api/12 --> |
| `400` | JSON | `name` is not 1–64 characters after trimming | «Укажите название полосы длиной от 1 до 64 символов.» (Give a lane name of 1 to 64 characters.) <!-- evidence/api/13 --> <!-- evidence/api/14 --> |
| `400` | JSON | Fewer than 3 or more than 64 vertices | «Для каждой полосы укажите от 3 до 64 вершин.» (Give 3 to 64 vertices for each lane.) <!-- evidence/api/15 --> <!-- zones.py:98-99 --> |
| `400` | JSON | A vertex is not two numbers from 0 to 1 | «Каждая вершина должна иметь две координаты от 0 до 1.» (Each vertex must have two coordinates from 0 to 1.) <!-- evidence/api/16 --> |
| `400` | JSON | Repeated vertex | «У полосы есть повторяющиеся вершины.» (The lane has repeated vertices.) <!-- evidence/api/17 --> |
| `400` | JSON | Zero area | «Площадь полосы должна быть больше нуля.» (The lane area must be greater than zero.) <!-- evidence/api/18 --> |
| `400` | JSON | Outline runs along the same segment twice | «Граница полосы проходит по одному отрезку дважды.» (The lane outline runs along the same segment twice.) <!-- zones.py:46-47 --> |
| `400` | JSON | Outline crosses itself | «Граница полосы пересекает саму себя.» (The lane outline crosses itself.) <!-- evidence/api/20 --> |
| `400` | JSON | Lane areas overlap | «Площади полос пересекаются. Можно оставить общую границу.» (The lane areas overlap. A shared border is allowed.) <!-- evidence/api/21 --> |
| `409` | JSON | `revision` is not the current revision | «Разметка уже изменилась. Обновите страницу.» (The layout has already changed. Reload the page.) <!-- evidence/api/04 --> |
| `413` | HTML | Body is too large (see Request) | No `error` field: Flask's page "413 Request Entity Too Large". <!-- evidence/api/24 --> <!-- AC-04 --> |
| `405` | HTML | `GET` on `/api/zones` | No `error` field: Flask's page "405 Method Not Allowed". <!-- evidence/api/26 --> <!-- app.py:52 --> |
| `400` | HTML | `Host` header is not `127.0.0.1` or `localhost` | No `error` field: Flask's page "400 Bad Request". <!-- evidence/api/25 --> <!-- app.py:27 --> |

A twisted outline with zero signed area, such as a symmetric bow tie, gets the zero-area error, not the self-crossing one. <!-- AC-02 --> <!-- evidence/api/19 -->

Checks run in this order: the body and the `revision` type (`400`), then the layout, first error found (`400`), then the revision (`409`). <!-- AC-04 --> <!-- app.py:54-60 --> <!-- storage.py:79-80 -->

A request with an old `revision` and an invalid layout gets `400`, not `409`. <!-- AC-04 -->

On `409`, read the state again and repeat the change. <!-- evidence/api/04 -->
