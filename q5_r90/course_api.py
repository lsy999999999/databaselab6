"""Course APIs used by the workbench; secrets remain outside experiment outputs."""
import http.cookiejar
import json
import pathlib
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
PLATFORM = "https://8.136.128.239"
LOCAL = "http://127.0.0.1:17890"


def request(path, body=None, local=False, timeout=40):
    headers = {}
    if local:
        base = LOCAL
        headers["Origin"] = PLATFORM
        data = None if body is None else json.dumps(body).encode()
        if body is not None:
            headers["Content-Type"] = "application/json"
    else:
        base = PLATFORM
        cookies = json.loads(pathlib.Path("/private/tmp/dbqo-course-session.json").read_text())
        headers["Cookie"] = "; ".join(f"{k}={v}" for k, v in cookies.items())
        data = None if body is None else urllib.parse.urlencode(body).encode()
        if body is not None:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(base + path, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"HTTP {error.code}: {error.read().decode()}") from error


def local_action(name, path, body):
    destination = ROOT / "actions" / name
    destination.mkdir(parents=True, exist_ok=False)
    (destination / "request.json").write_text(json.dumps(body, indent=2))
    started = time.monotonic()
    data = request(path, body, local=True, timeout=900)
    (destination / "response.json").write_text(json.dumps(data, indent=2))
    previous = None
    if data.get("queued"):
        task_id = data["task"]["task_id"]
        while True:
            state = request(f"/api/v1/tasks/{task_id}", local=True)
            (destination / "task.json").write_text(json.dumps(state, indent=2))
            task = state.get("task", state)
            progress = (task.get("status"), task.get("phase"), task.get("progress_percent"))
            if progress != previous:
                print(name, progress, flush=True)
                previous = progress
            if task.get("status") in {"succeeded", "failed", "cancelled"}:
                if task.get("status") != "succeeded":
                    raise RuntimeError(json.dumps(state))
                data = state
                break
            time.sleep(5)
    (destination / "timing.json").write_text(json.dumps({"wall_seconds": time.monotonic()-started}, indent=2))
    return data


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("name")
    parser.add_argument("path")
    parser.add_argument("body_json")
    args = parser.parse_args()
    result = local_action(args.name, args.path, json.loads(args.body_json))
    print(json.dumps(result), flush=True)
