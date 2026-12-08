"""Probe the local API of ITS Lane Monitor and save raw requests and responses.

It changes the lane layout, so it runs against a SEPARATE test instance.
Easiest: let the script start and stop one with a fresh data-test database:

    .venv\\Scripts\\python.exe tools\\api_probe.py --spawn

Or start the instance yourself and point the script at it:

    .venv\\Scripts\\python.exe app.py --port 8770 --data-dir data-test
    .venv\\Scripts\\python.exe tools\\api_probe.py --port 8770

Results go to evidence/api/: one file per case plus summary.md.
Only the Python standard library is used.
"""

import argparse
import json
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "evidence" / "api"

DEFAULT_ZONES = [
    {"id": "1", "name": "Полоса 1",
     "points": [[.27, .31], [.395, .31], [.625, .98], [.25, .98], [.226, .62]]},
    {"id": "2", "name": "Полоса 2",
     "points": [[.395, .31], [.63, .31], [1., .84], [1., .98], [.625, .98]]},
]


def call(base, method, path, body=None, raw=None, headers=None):
    data = raw if raw is not None else (
        json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None)
    request = urllib.request.Request(base + path, data=data, method=method)
    if body is not None:
        request.add_header("Content-Type", "application/json")
    for key, value in (headers or {}).items():
        request.add_header(key, value)
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.status, dict(response.headers), response.read()
    except urllib.error.HTTPError as error:
        return error.code, dict(error.headers), error.read()


def pretty(content):
    text = content.decode("utf-8", errors="replace")
    try:
        return json.dumps(json.loads(text), ensure_ascii=False, indent=2)
    except ValueError:
        return text[:1500] + ("\n... (truncated)" if len(text) > 1500 else "")


def spawn(port):
    """Start a throwaway app instance with a fresh database and wait until it answers."""
    data_dir = ROOT / "data-test"
    shutil.rmtree(data_dir, ignore_errors=True)
    process = subprocess.Popen([sys.executable, str(ROOT / "app.py"), "--port", str(port),
                                "--data-dir", str(data_dir)], cwd=ROOT)
    for _ in range(120):
        time.sleep(1)
        if process.poll() is not None:
            raise SystemExit(f"Test instance exited with code {process.returncode}.")
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=2):
                return process
        except OSError:
            pass
    process.terminate()
    raise SystemExit("Test instance did not start within 120 s.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8770)
    parser.add_argument("--spawn", action="store_true",
                        help="Start and stop a test instance with a fresh data-test database")
    args = parser.parse_args()
    process = spawn(args.port) if args.spawn else None
    try:
        probe(args.port)
    finally:
        if process is not None:
            process.terminate()
            process.wait(timeout=10)


def probe(port):
    base = f"http://127.0.0.1:{port}"
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    number = 0

    def case(name, note, method, path, body=None, raw=None, headers=None):
        nonlocal number
        number += 1
        status, response_headers, content = call(base, method, path, body, raw, headers)
        sent = (raw[:200].decode("utf-8", errors="replace") + ("..." if len(raw) > 200 else "")
                if raw is not None else
                json.dumps(body, ensure_ascii=False, indent=2) if body is not None else "")
        if len(sent) > 1500:
            sent = sent[:1500] + f"\n... (truncated, {len(sent)} characters in total)"
        content_type = response_headers.get("Content-Type", "")
        report = (f"# {number:02d} {name}\n\n{note}\n\n## Request\n\n{method} {path}\n"
                  + "".join(f"{k}: {v}\n" for k, v in (headers or {}).items())
                  + (f"\n{sent}\n" if sent else "")
                  + f"\n## Response\n\nHTTP {status}\nContent-Type: {content_type}\n\n{pretty(content)}\n")
        (OUT / f"{number:02d}-{name}.txt").write_text(report, encoding="utf-8")
        rows.append((number, name, method, path, status, content_type.split(";")[0], note))
        print(f"{number:02d} {name:28} HTTP {status}")
        try:
            return json.loads(content)
        except ValueError:
            return None

    # Wait for the first counted passages, so that a layout change visibly resets the stats.
    for _ in range(90):
        with urllib.request.urlopen(base + "/api/state", timeout=5) as response:
            if json.load(response).get("recent"):
                break
        time.sleep(1)
    state = case("get-state", "Current state, after the first passages were counted.", "GET", "/api/state")
    if not isinstance(state, dict) or "revision" not in state:
        raise SystemExit("GET /api/state did not return a state. Is the test instance running?")
    rev = state["revision"]
    zones = state["zones"]

    case("put-same-layout", "Same layout as saved: expect 200 and the same revision.",
         "PUT", "/api/zones", {"revision": rev, "zones": zones})
    changed = json.loads(json.dumps(DEFAULT_ZONES))
    changed[0]["points"][0] = [.28, .31]
    after = case("put-changed-layout", "Changed layout: expect 200, a new revision and reset stats.",
                 "PUT", "/api/zones", {"revision": rev, "zones": changed})
    new_rev = after["revision"] if isinstance(after, dict) else rev
    case("put-stale-revision", "Old revision: expect 409.",
         "PUT", "/api/zones", {"revision": rev, "zones": DEFAULT_ZONES})
    case("put-no-revision", "No revision field: expect 400.",
         "PUT", "/api/zones", {"zones": DEFAULT_ZONES})
    case("put-revision-string", "Revision as a string: expect 400.",
         "PUT", "/api/zones", {"revision": str(new_rev), "zones": DEFAULT_ZONES})
    case("put-revision-bool", "Revision true (bool is not int): expect 400.",
         "PUT", "/api/zones", {"revision": True, "zones": DEFAULT_ZONES})
    case("put-zones-missing", "No zones field: expect 400.",
         "PUT", "/api/zones", {"revision": new_rev})
    case("put-three-lanes", "Three lanes: expect 400.",
         "PUT", "/api/zones", {"revision": new_rev, "zones": DEFAULT_ZONES + [
             {"id": "3", "name": "Полоса 3", "points": [[0, 0], [.1, 0], [.1, .1]]}]})
    case("put-bad-id", "Lane id 3: expect 400.",
         "PUT", "/api/zones", {"revision": new_rev, "zones": [
             {"id": "3", "name": "Полоса 3", "points": [[0, 0], [.1, 0], [.1, .1]]}]})
    case("put-numeric-id", "Lane id as number 1: expect 400.",
         "PUT", "/api/zones", {"revision": new_rev, "zones": [
             {"id": 1, "name": "Полоса 1", "points": [[0, 0], [.1, 0], [.1, .1]]}]})
    case("put-duplicate-id", "Two lanes with id 1: expect 400.",
         "PUT", "/api/zones", {"revision": new_rev, "zones": [
             {"id": "1", "name": "A", "points": [[0, 0], [.1, 0], [.1, .1]]},
             {"id": "1", "name": "B", "points": [[.5, .5], [.6, .5], [.6, .6]]}]})
    case("put-empty-name", "Blank name: expect 400.",
         "PUT", "/api/zones", {"revision": new_rev, "zones": [
             {"id": "1", "name": "   ", "points": [[0, 0], [.1, 0], [.1, .1]]}]})
    case("put-long-name", "Name of 65 characters: expect 400.",
         "PUT", "/api/zones", {"revision": new_rev, "zones": [
             {"id": "1", "name": "x" * 65, "points": [[0, 0], [.1, 0], [.1, .1]]}]})
    case("put-two-points", "Lane with 2 points: expect 400.",
         "PUT", "/api/zones", {"revision": new_rev, "zones": [
             {"id": "1", "name": "Полоса 1", "points": [[0, 0], [.1, .1]]}]})
    case("put-coordinate-out-of-range", "Coordinate 1.5: expect 400.",
         "PUT", "/api/zones", {"revision": new_rev, "zones": [
             {"id": "1", "name": "Полоса 1", "points": [[0, 0], [1.5, 0], [.1, .1]]}]})
    case("put-duplicate-vertex", "Repeated vertex: expect 400.",
         "PUT", "/api/zones", {"revision": new_rev, "zones": [
             {"id": "1", "name": "Полоса 1", "points": [[0, 0], [.1, 0], [.1, 0], [.1, .1]]}]})
    case("put-zero-area", "Three points on one line: expect 400.",
         "PUT", "/api/zones", {"revision": new_rev, "zones": [
             {"id": "1", "name": "Полоса 1", "points": [[0, 0], [.1, .1], [.2, .2]]}]})
    case("put-self-intersecting", "Symmetric bow-tie: its signed area is zero. Which error wins?",
         "PUT", "/api/zones", {"revision": new_rev, "zones": [
             {"id": "1", "name": "Полоса 1", "points": [[.1, .1], [.3, .3], [.3, .1], [.1, .3]]}]})
    case("put-self-intersecting-asymmetric", "Asymmetric bow-tie (non-zero signed area): expect 400.",
         "PUT", "/api/zones", {"revision": new_rev, "zones": [
             {"id": "1", "name": "Полоса 1", "points": [[.1, .1], [.4, .3], [.4, .1], [.1, .35]]}]})
    case("put-overlapping-lanes", "Lane 2 overlaps lane 1: expect 400.",
         "PUT", "/api/zones", {"revision": new_rev, "zones": [
             DEFAULT_ZONES[0], dict(DEFAULT_ZONES[0], id="2", name="Полоса 2")]})
    case("put-invalid-json", "Body is not JSON: expect 400.",
         "PUT", "/api/zones", raw=b"{not json", headers={"Content-Type": "application/json"})
    case("put-no-content-type", "Valid JSON without Content-Type: expect 400?",
         "PUT", "/api/zones",
         raw=json.dumps({"revision": new_rev, "zones": DEFAULT_ZONES}).encode("utf-8"))
    case("put-body-too-large", "Body over 64 KB: expect 413. Is the body JSON or HTML?",
         "PUT", "/api/zones", {"revision": new_rev, "zones": [], "pad": "x" * 70000})
    case("get-untrusted-host", "Host header not in TRUSTED_HOSTS: expect 400. JSON or HTML?",
         "GET", "/api/state", headers={"Host": "example.com"})
    case("get-zones-wrong-method", "GET on a PUT-only route: expect 405.",
         "GET", "/api/zones")
    empty = case("put-empty-layout", "Empty list of lanes: accepted? Counting stops?",
                 "PUT", "/api/zones", {"revision": new_rev, "zones": []})
    last_rev = empty["revision"] if isinstance(empty, dict) else new_rev
    case("put-restore-default", "Restore the default layout.",
         "PUT", "/api/zones", {"revision": last_rev, "zones": DEFAULT_ZONES})
    case("get-health", "Health check (not in the API reference scope).", "GET", "/api/health")

    lines = ["# API probe summary", "", f"Target: {base}", "",
             "| # | Case | Request | HTTP | Content-Type | What it checks |",
             "|---|---|---|---|---|---|"]
    lines += [f"| {n:02d} | [{name}]({n:02d}-{name}.txt) | {m} {p} | {s} | {ct} | {note} |"
              for n, name, m, p, s, ct, note in rows]
    (OUT / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nSaved to {OUT}")


if __name__ == "__main__":
    main()
