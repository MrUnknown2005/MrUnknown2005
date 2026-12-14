#!/usr/bin/env python3
"""Regenerate the profile hero cards and README block from config/profile.json.

Two hero cards are produced from the same config — one for light mode and one for
dark — so the page is designed for both GitHub themes instead of one flat image
sitting on whichever background the reader happens to use.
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

BEGIN = "<!-- BEGIN:AUTO -->"
END = "<!-- END:AUTO -->"

SERIF = "Georgia, 'Iowan Old Style', 'Times New Roman', serif"
MONO = (
    "ui-monospace, SFMono-Regular, Menlo, Consolas, "
    "'Liberation Mono', monospace"
)

WIDTH = 880
HEIGHT = 520
PAD = 64
RIGHT = WIDTH - PAD

PALETTES = {
    "light": {
        "paper": "#F4F1EA",
        "ink": "#14110F",
        "muted": "#6B635C",
        "rule": "#D5CCBC",
        "accent": "#B4472E",
    },
    "dark": {
        "paper": "#14120F",
        "ink": "#F4F1EA",
        "muted": "#9A9187",
        "rule": "#302B25",
        "accent": "#E07A5F",
    },
}


def esc(value: str) -> str:
    return html.escape(str(value), quote=True)


def clip(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[: limit - 1] + "…"


def load_config() -> dict:
    with CONFIG.open(encoding="utf-8") as fh:
        return json.load(fh)


def selected_repos(cfg: dict) -> list[dict]:
    repos = cfg.get("repos", [])
    chosen = [r for r in repos if r.get("selected")][:3]
    return chosen or repos[:3]


def render_hero_svg(cfg: dict, pal: dict) -> str:
    repos = cfg.get("repos", [])
    shown = selected_repos(cfg)
    total = len(repos)

    body: list[str] = [
        f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" '
        f'fill="{pal["paper"]}" stroke="{pal["rule"]}"/>',
        f'<text class="label" x="{PAD}" y="64" fill="{pal["muted"]}">'
        f'{esc(cfg.get("label", "PORTFOLIO"))}</text>',
        f'<text class="name" x="{PAD}" y="142" fill="{pal["ink"]}">'
        f'{esc(cfg.get("name", ""))}</text>',
        f'<text class="tagline" x="{PAD}" y="180" fill="{pal["muted"]}">'
        f'{esc(cfg.get("tagline", ""))}</text>',
        f'<line x1="{PAD}" y1="210" x2="{RIGHT}" y2="210" stroke="{pal["rule"]}"/>',
        f'<text class="label" x="{PAD}" y="248" fill="{pal["muted"]}">SELECTED WORK</text>',
        f'<text class="label" x="{RIGHT}" y="248" text-anchor="end" '
        f'fill="{pal["muted"]}">{len(shown):02d} / {total:02d}</text>',
    ]

    row_y = 292
    for index, repo in enumerate(shown, start=1):
        title = repo.get("title") or repo["name"]
        body.append(
            f'<text class="index" x="{PAD}" y="{row_y}" fill="{pal["accent"]}">'
            f"{index:02d}</text>"
        )
        body.append(
            f'<text class="title" x="{PAD + 44}" y="{row_y}" fill="{pal["ink"]}">'
            f"{esc(title)}</text>"
        )
        language = repo.get("language")
        if language:
            body.append(
                f'<text class="meta" x="{RIGHT}" y="{row_y}" text-anchor="end" '
                f'fill="{pal["muted"]}">{esc(language)}</text>'
            )
        body.append(
            f'<text class="desc" x="{PAD + 44}" y="{row_y + 20}" fill="{pal["muted"]}">'
            f'{esc(clip(repo.get("description", ""), 62))}</text>'
        )
        row_y += 58

    body.extend(
        [
            f'<line x1="{PAD}" y1="452" x2="{RIGHT}" y2="452" stroke="{pal["rule"]}"/>',
            f'<text class="meta" x="{PAD}" y="482" fill="{pal["muted"]}">'
            f'github.com/{esc(cfg.get("username", ""))}</text>',
            f'<text class="meta" x="{RIGHT}" y="482" text-anchor="end" '
            f'fill="{pal["muted"]}">{total:02d} PUBLIC REPOSITORIES</text>',
        ]
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="{esc(cfg.get("name", ""))} — {esc(cfg.get("tagline", ""))}">
  <style>
    .label   {{ font-family: {MONO}; font-size: 10.5px; letter-spacing: 2.4px; }}
    .name    {{ font-family: {SERIF}; font-size: 66px; font-weight: 700; letter-spacing: -1.5px; }}
    .tagline {{ font-family: {SERIF}; font-size: 19px; font-style: italic; }}
    .index   {{ font-family: {MONO}; font-size: 12px; letter-spacing: 1px; }}
    .title   {{ font-family: {SERIF}; font-size: 20px; font-weight: 700; }}
    .desc    {{ font-family: {SERIF}; font-size: 14.5px; }}
    .meta    {{ font-family: {MONO}; font-size: 11.5px; letter-spacing: 0.6px; }}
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
        sys.exit(
            f"README.md is missing {BEGIN} / {END}; refusing to overwrite it."
        )
    start = text.index(BEGIN) + len(BEGIN)
    end = text.index(END)
    if end < start:
        sys.exit("README.md has its AUTO markers in the wrong order.")
    README.write_text(f"{text[:start]}\n{block}\n{text[end:]}", encoding="utf-8")


def main() -> None:
    cfg = load_config()
    ASSETS.mkdir(parents=True, exist_ok=True)

    for name, palette in PALETTES.items():
        path = ASSETS / f"hero-{name}.svg"
        path.write_text(render_hero_svg(cfg, palette), encoding="utf-8")
        print(f"rendered {path.relative_to(ROOT)}")

    write_readme_block(render_readme_block(cfg))
    print(f"updated  {README.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
