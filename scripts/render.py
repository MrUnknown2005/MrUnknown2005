#!/usr/bin/env python3
"""Regenerate the profile hero card and README block from config/profile.json.

The card is the same visual language as the portfolio site — near-black, cream type,
one accent — so the profile reads as the front door to https://mrunknown2005.github.io/
rather than a separate design.
"""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "profile.json"
README = ROOT / "README.md"
ASSETS = ROOT / "assets"
HERO = ASSETS / "hero.svg"

BEGIN = "<!-- BEGIN:AUTO -->"
END = "<!-- END:AUTO -->"

SANS = (
    "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', "
    "Arial, sans-serif"
)
MONO = (
    "ui-monospace, 'Cascadia Mono', SFMono-Regular, Consolas, "
    "'Liberation Mono', monospace"
)

WIDTH = 880
HEIGHT = 360
PAD = 64
RIGHT = WIDTH - PAD

BG = "#0B0B0C"
FG = "#F2F0EB"
MUTED = "#8A8780"
LINE = "#232323"
ACCENT = "#FF5C35"

SITE = "mrunknown2005.github.io"
HEADLINE_SIZE = 50
HEADLINE_STEP = 58
HEADLINE_FIRST = 146


def esc(value: str) -> str:
    return html.escape(str(value), quote=True)


def load_config() -> dict:
    with CONFIG.open(encoding="utf-8") as fh:
        return json.load(fh)


def render_hero_svg(cfg: dict) -> str:
    headline = cfg.get("headline") or ["Software that", "runs on your", "machine."]
    label = f"{cfg.get('name', '').upper()} / {cfg.get('label', 'PORTFOLIO')}"

    body = [
        f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" '
        f'fill="{BG}" stroke="{LINE}"/>',
        f'<text class="label" x="{PAD}" y="64" fill="{MUTED}">{esc(label)}</text>',
    ]

    for index, line in enumerate(headline):
        baseline = HEADLINE_FIRST + index * HEADLINE_STEP
        body.append(
            f'<text class="headline" x="{PAD}" y="{baseline}">{esc(line)}</text>'
        )

    body.extend(
        [
            f'<text class="mono" x="{PAD}" y="306" fill="{MUTED}">'
            f"{esc(cfg.get('tagline', '').upper())}</text>",
            f'<text class="mono" x="{RIGHT}" y="306" text-anchor="end" '
            f'fill="{ACCENT}">{esc(SITE)} ↗</text>',
            f'<line x1="{PAD}" y1="330" x2="{RIGHT}" y2="330" stroke="{LINE}"/>',
            # a single accent segment sweeping the rule, once every six seconds
            '<rect x="-120" y="329" width="120" height="2" fill="' + ACCENT + '">'
            '<animate attributeName="x" values="-120;816" dur="6s" '
            'repeatCount="indefinite"/>'
            '<animate attributeName="opacity" values="0;1;1;0" '
            'keyTimes="0;0.15;0.85;1" dur="6s" repeatCount="indefinite"/>'
            "</rect>",
        ]
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="{esc(cfg.get("name", ""))} — {' '.join(headline)}">
  <style>
    .label    {{ font-family: {MONO}; font-size: 10.5px; letter-spacing: 2.4px; }}
    .headline {{ font-family: {SANS}; font-size: {HEADLINE_SIZE}px; font-weight: 700; letter-spacing: -1.8px; fill: {FG}; }}
    .mono     {{ font-family: {MONO}; font-size: 11px; letter-spacing: 1.6px; }}
  </style>
  {"".join(body)}
</svg>
"""


def md_cell(text: str) -> str:
    return str(text).replace("|", "\\|").strip()


def render_readme_block(cfg: dict) -> str:
    user = cfg.get("username", "")
    repos = cfg.get("repos", [])

    rows = []
    for repo in repos:
        url = f"https://github.com/{user}/{repo['name']}"
        language = repo.get("language") or "—"
        rows.append(
            f"| [`{md_cell(repo['name'])}`]({url}) "
            f"| {md_cell(repo.get('description', ''))} "
            f"| `{md_cell(language)}` |"
        )

    table = "\n".join(
        ["| Repository | What it is | Stack |", "| :-- | :-- | :-- |", *rows]
    )

    languages = []
    for repo in repos:
        language = repo.get("language")
        if language and language not in languages:
            languages.append(language)

    count = len(repos)
    noun = "repository" if count == 1 else "repositories"

    return (
        f"{table}\n\n"
        f'<sub>{count} public {noun} · {esc(", ".join(languages))} · '
        f"[refreshed weekly](.github/workflows/profile.yml)</sub>"
    )


def write_readme_block(block: str) -> None:
    text = README.read_text(encoding="utf-8")
    if BEGIN not in text or END not in text:
        sys.exit(f"README.md is missing {BEGIN} / {END}; refusing to overwrite it.")
    start = text.index(BEGIN) + len(BEGIN)
    end = text.index(END)
    if end < start:
        sys.exit("README.md has its AUTO markers in the wrong order.")
    README.write_text(f"{text[:start]}\n{block}\n{text[end:]}", encoding="utf-8")


def main() -> None:
    cfg = load_config()
    ASSETS.mkdir(parents=True, exist_ok=True)
    HERO.write_text(render_hero_svg(cfg), encoding="utf-8")
    print(f"rendered {HERO.relative_to(ROOT)}")
    write_readme_block(render_readme_block(cfg))
    print(f"updated  {README.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
