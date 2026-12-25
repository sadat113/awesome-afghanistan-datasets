#!/usr/bin/env python3
"""Fetch the last 14 days of GitHub repository traffic into a public, token-free JSON snapshot."""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "data" / "github_traffic.json"
API = "https://api.github.com/repos/sadat113/awesome-afghanistan-datasets/traffic"
API_VERSION = "2026-03-10"


def empty_snapshot(status: str, error_code: int | None = None) -> dict:
    result = {
        "schema_version": 1,
        "status": status,
        "repository": "sadat113/awesome-afghanistan-datasets",
        "metric_scope": "repository",
        "window_days": 14,
        "updated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "views": {"count": None, "uniques": None, "daily": []},
        "clones": {"count": None, "uniques": None, "daily": []},
    }
    if error_code is not None:
        result["http_status"] = error_code
    return result


def write_snapshot(data: dict) -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temporary = OUTPUT.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(OUTPUT)


def fetch_endpoint(name: str, token: str) -> dict:
    request = urllib.request.Request(
        f"{API}/{name}?per=day",
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": API_VERSION,
            "User-Agent": "awesome-afghanistan-datasets-traffic-updater",
        },
        method="GET",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if not isinstance(payload, dict) or not isinstance(payload.get(name), list):
        raise ValueError(f"GitHub returned an unexpected {name} traffic response.")
    return payload


def normalize_series(payload: dict, key: str) -> dict:
    count = payload.get("count", 0)
    uniques = payload.get("uniques", 0)
    days = []
    for row in payload.get(key, []):
        timestamp = row.get("timestamp")
        if not isinstance(timestamp, str) or not timestamp.endswith("Z"):
            continue
        days.append({
            "timestamp": timestamp,
            "count": max(0, int(row.get("count", 0))),
            "uniques": max(0, int(row.get("uniques", 0))),
        })
    days.sort(key=lambda item: item["timestamp"])
    return {
        "count": max(0, int(count)),
        "uniques": max(0, int(uniques)),
        "daily": days[-14:],
    }


def main() -> int:
    token = os.environ.get("GITHUB_TRAFFIC_TOKEN", "").strip()
    if not token:
        if not OUTPUT.exists():
            write_snapshot(empty_snapshot("setup_required"))
        print("Traffic update skipped: REPO_TRAFFIC_TOKEN is not configured. Existing verified data was preserved.")
        return 0

    try:
        views = fetch_endpoint("views", token)
        clones = fetch_endpoint("clones", token)
    except urllib.error.HTTPError as error:
        if error.code in (401, 403, 404):
            write_snapshot(empty_snapshot("permission_required", error.code))
            print(f"GitHub traffic API did not authorize the request (HTTP {error.code}); no private response data was stored.")
            return 0
        raise
    except (urllib.error.URLError, TimeoutError) as error:
        print(f"GitHub traffic API request failed: {type(error).__name__}.")
        return 1

    snapshot = {
        "schema_version": 1,
        "status": "ready",
        "repository": "sadat113/awesome-afghanistan-datasets",
        "metric_scope": "repository",
        "window_days": 14,
        "updated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "views": normalize_series(views, "views"),
        "clones": normalize_series(clones, "clones"),
    }
    write_snapshot(snapshot)
    print(
        "Updated GitHub repository traffic snapshot: "
        f"{snapshot['views']['count']} views, {snapshot['views']['uniques']} unique visitors, "
        f"{snapshot['clones']['count']} clones and {snapshot['clones']['uniques']} unique cloners."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
