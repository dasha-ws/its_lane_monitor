# API probe summary

Target: http://127.0.0.1:8770

| # | Case | Request | HTTP | Content-Type | What it checks |
|---|---|---|---|---|---|
| 01 | [get-state](01-get-state.txt) | GET /api/state | 200 | application/json | Current state, after the first passages were counted. |
| 02 | [put-same-layout](02-put-same-layout.txt) | PUT /api/zones | 200 | application/json | Same layout as saved: expect 200 and the same revision. |
| 03 | [put-changed-layout](03-put-changed-layout.txt) | PUT /api/zones | 200 | application/json | Changed layout: expect 200, a new revision and reset stats. |
| 04 | [put-stale-revision](04-put-stale-revision.txt) | PUT /api/zones | 409 | application/json | Old revision: expect 409. |
| 05 | [put-no-revision](05-put-no-revision.txt) | PUT /api/zones | 400 | application/json | No revision field: expect 400. |
| 06 | [put-revision-string](06-put-revision-string.txt) | PUT /api/zones | 400 | application/json | Revision as a string: expect 400. |
| 07 | [put-revision-bool](07-put-revision-bool.txt) | PUT /api/zones | 400 | application/json | Revision true (bool is not int): expect 400. |
| 08 | [put-zones-missing](08-put-zones-missing.txt) | PUT /api/zones | 400 | application/json | No zones field: expect 400. |
| 09 | [put-three-lanes](09-put-three-lanes.txt) | PUT /api/zones | 400 | application/json | Three lanes: expect 400. |
| 10 | [put-bad-id](10-put-bad-id.txt) | PUT /api/zones | 400 | application/json | Lane id 3: expect 400. |
| 11 | [put-numeric-id](11-put-numeric-id.txt) | PUT /api/zones | 400 | application/json | Lane id as number 1: expect 400. |
| 12 | [put-duplicate-id](12-put-duplicate-id.txt) | PUT /api/zones | 400 | application/json | Two lanes with id 1: expect 400. |
| 13 | [put-empty-name](13-put-empty-name.txt) | PUT /api/zones | 400 | application/json | Blank name: expect 400. |
| 14 | [put-long-name](14-put-long-name.txt) | PUT /api/zones | 400 | application/json | Name of 65 characters: expect 400. |
| 15 | [put-two-points](15-put-two-points.txt) | PUT /api/zones | 400 | application/json | Lane with 2 points: expect 400. |
| 16 | [put-coordinate-out-of-range](16-put-coordinate-out-of-range.txt) | PUT /api/zones | 400 | application/json | Coordinate 1.5: expect 400. |
| 17 | [put-duplicate-vertex](17-put-duplicate-vertex.txt) | PUT /api/zones | 400 | application/json | Repeated vertex: expect 400. |
| 18 | [put-zero-area](18-put-zero-area.txt) | PUT /api/zones | 400 | application/json | Three points on one line: expect 400. |
| 19 | [put-self-intersecting](19-put-self-intersecting.txt) | PUT /api/zones | 400 | application/json | Symmetric bow-tie: its signed area is zero. Which error wins? |
| 20 | [put-self-intersecting-asymmetric](20-put-self-intersecting-asymmetric.txt) | PUT /api/zones | 400 | application/json | Asymmetric bow-tie (non-zero signed area): expect 400. |
| 21 | [put-overlapping-lanes](21-put-overlapping-lanes.txt) | PUT /api/zones | 400 | application/json | Lane 2 overlaps lane 1: expect 400. |
| 22 | [put-invalid-json](22-put-invalid-json.txt) | PUT /api/zones | 400 | application/json | Body is not JSON: expect 400. |
| 23 | [put-no-content-type](23-put-no-content-type.txt) | PUT /api/zones | 400 | application/json | Valid JSON without Content-Type: expect 400? |
| 24 | [put-body-too-large](24-put-body-too-large.txt) | PUT /api/zones | 413 | text/html | Body over 64 KB: expect 413. Is the body JSON or HTML? |
| 25 | [get-untrusted-host](25-get-untrusted-host.txt) | GET /api/state | 400 | text/html | Host header not in TRUSTED_HOSTS: expect 400. JSON or HTML? |
| 26 | [get-zones-wrong-method](26-get-zones-wrong-method.txt) | GET /api/zones | 405 | text/html | GET on a PUT-only route: expect 405. |
| 27 | [put-empty-layout](27-put-empty-layout.txt) | PUT /api/zones | 200 | application/json | Empty list of lanes: accepted? Counting stops? |
| 28 | [put-restore-default](28-put-restore-default.txt) | PUT /api/zones | 200 | application/json | Restore the default layout. |
| 29 | [get-health](29-get-health.txt) | GET /api/health | 200 | application/json | Health check (not in the API reference scope). |
