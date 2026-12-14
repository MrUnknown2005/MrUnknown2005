#!/usr/bin/env python3
"""Refresh repo metadata in config/profile.json from the GitHub API.

Only rewrites factual fields (language, description when blank, stars, last push).
Curated descriptions and ordering are preserved. New public repos are appended.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "profile.json"
API = "https://api.github.com"


def fetch_repos(user: str) -> list[dict]:
    url = f"{API}/users/{user}/repos?per_page=100&sort=pushed"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-refresh",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        sys.exit(f"GitHub API returned HTTP {exc.code} for {url}")
    except urllib.error.URLError as exc:
        sys.exit(f"could not reach the GitHub API: {exc.reason}")


def main() -> None:
    with CONFIG.open(encoding="utf-8") as fh:
        cfg = json.load(fh)

    user = cfg["username"]
    live = {
        repo["name"]: repo
        for repo in fetch_repos(user)
        if not repo.get("fork") and repo["name"] != user
    }

    configured = cfg.get("repos", [])
    seen = set()

    for entry in configured:
        name = entry["name"]
        seen.add(name)
        remote = live.get(name)
        if not remote:
            continue
        if remote.get("language"):
            entry["language"] = remote["language"]
        if not entry.get("description") and remote.get("description"):
            entry["description"] = remote["description"]
        entry["stars"] = remote.get("stargazers_count", 0)
        entry["pushed_at"] = remote.get("pushed_at", "")

    for name, remote in live.items():
        if name in seen:
            continue
        configured.append(
            {
                "name": name,
                "description": remote.get("description") or "",
                "language": remote.get("language") or "",
                "stars": remote.get("stargazers_count", 0),
                "pushed_at": remote.get("pushed_at", ""),
            }
        )

    cfg["repos"] = configured
    payload = json.dumps(cfg, indent=2, ensure_ascii=False) + "\n"
    CONFIG.write_text(payload, encoding="utf-8")
    print(f"refreshed {len(configured)} repos from the GitHub API")


if __name__ == "__main__":
    main()
