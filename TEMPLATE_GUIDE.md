# Terminal profile template

A GitHub profile README that renders as a terminal window. Everything on the page —
the artwork and the repo table — is generated from one JSON file.

## Use it as a template

This repo is marked as a GitHub template. Click **Use this template → Create a new
repository** and name it **exactly your username**. That name is what makes GitHub
render it at the top of your profile.

> Only a repo named `<your-username>/<your-username>` shows up on your profile.

## Configure

Edit [`config/profile.json`](config/profile.json):

| Field | Meaning |
| :-- | :-- |
| `username` | Your GitHub login. Also used to build repo links. |
| `name` | The name shown after `$ whoami`. |
| `tagline` | The muted line under your name. |
| `prompt_host` | Host shown in the window title (`user@host`). |
| `accent` | Hex colour for repo names and the caret. |
| `repos` | The `$ ls ~/work` listing and the README table, in order. |

Each entry in `repos` takes `name`, `description`, `language`, and optionally
`stars` / `pushed_at`, which the refresh step fills in for you.

Your own wording lives in `description`. The refresh step only replaces it when it
is empty, so anything you write by hand survives every update.

## Regenerate

```bash
python scripts/refresh.py   # pull stars, languages, last push from the GitHub API
python scripts/render.py    # rewrite assets/*.svg and the README block
```

`refresh.py` reads `GITHUB_TOKEN` if it is set and falls back to unauthenticated
requests (60 per hour) if it is not.

`render.py` only replaces the text between `<!-- BEGIN:AUTO -->` and `<!-- END:AUTO -->`.
If those markers are missing it exits without touching the README.

## Automation

[`.github/workflows/profile.yml`](.github/workflows/profile.yml) runs every Monday at
04:00 UTC, or on demand from the **Actions** tab. It commits only when the generated
files actually differ, so quiet weeks leave no commit behind.

## Files

```
README.md                       the profile page
config/profile.json             the only file you need to edit
assets/terminal.svg             generated terminal window
assets/divider.svg              generated rule
scripts/render.py               config -> SVG + README block
scripts/refresh.py              GitHub API -> config
.github/workflows/profile.yml   weekly refresh
```
