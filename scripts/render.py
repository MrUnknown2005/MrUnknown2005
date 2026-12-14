#!/usr/bin/env python3
"""Regenerate the profile README block and terminal SVG from config/profile.json.

Everything the profile displays is derived from the config file. Edit the config,
run this, and both the artwork and the README follow.
"""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "profile.json"
README = ROOT / "README.md"
TERMINAL_SVG = ROOT / "assets" / "terminal.svg"
DIVIDER_SVG = ROOT / "assets" / "divider.svg"

BEGIN = "<!-- BEGIN:AUTO -->"
END = "<!-- END:AUTO -->"

FONT = (
    "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, "
    "'Liberation Mono', monospace"
)

# terminal window geometry
WIDTH = 880
PAD = 32
FONT_SIZE = 15
CHAR_W = 9.0
LINE_H = 26
TITLE_H = 46
MAX_CHARS = int((WIDTH - PAD * 2) / CHAR_W)

BG = "#0d1117"
TITLEBAR = "#161b22"
BORDER = "#30363d"
TEXT = "#c9d1d9"
BRIGHT = "#f0f6fc"
MUTED = "#8b949e"
BLUE = "#79c0ff"


def esc(value: str) -> str:
    return html.escape(str(value), quote=True)


def clip(text: str, limit: int = MAX_CHARS) -> str:
    return text if len(text) <= limit else text[: limit - 1] + "…"


def load_config() -> dict:
    with CONFIG.open(encoding="utf-8") as fh:
        return json.load(fh)


def terminal_lines(cfg: dict) -> list[list[tuple[str, str]] | None]:
    accent = cfg.get("accent", "#7ee787")
    repos = cfg.get("repos", [])
    name_w = max((len(r["name"]) for r in repos), default=0) + 1
    name_w = max(name_w, 12)

    lines: list[list[tuple[str, str]] | None] = []
    lines.append([("$ ", BLUE), ("whoami", TEXT)])
    lines.append([("> ", accent), (cfg.get("name", ""), BRIGHT)])
    lines.append([("  ", MUTED), (cfg.get("tagline", ""), MUTED)])
    lines.append(None)
    lines.append([("$ ", BLUE), ("ls ~/work", TEXT)])
    for repo in repos:
        label = "  " + (repo["name"] + "/").ljust(name_w + 1)
        lines.append(
            [(label, accent), (clip(repo.get("description", "")), TEXT)]
        )
    if not repos:
        lines.append([("  ", MUTED), ("(nothing here yet)", MUTED)])
    lines.append(None)
    lines.append([("$ ", BLUE), ("", accent)])
    return lines


def render_terminal_svg(cfg: dict) -> str:
    lines = terminal_lines(cfg)
    first_baseline = TITLE_H + 26 + 12
    last_baseline = first_baseline + (len(lines) - 1) * LINE_H
    height = last_baseline + 30

    ps1 = f"{cfg.get('username', '')}@{cfg.get('prompt_host', 'unknown')}: ~"

    body: list[str] = []
    for index, spans in enumerate(lines):
        baseline = first_baseline + index * LINE_H
        if spans is None:
            continue
        # The final "$ " line carries the blinking caret instead of text.
        is_caret_line = index == len(lines) - 1
        parts = []
        for text, color in spans:
            if text:
                parts.append(f'<tspan fill="{color}">{esc(text)}</tspan>')
        body.append(
            f'<text x="{PAD}" y="{baseline}">{"".join(parts)}</text>'
        )
        if is_caret_line:
            caret_x = PAD + len("$ ") * CHAR_W
            body.append(
                f'<rect x="{caret_x:.1f}" y="{baseline - 13}" '
                f'width="{CHAR_W - 1:.1f}" height="17" fill="{cfg.get("accent", "#7ee787")}">'
                '<animate attributeName="opacity" values="1;1;0;0" '
                'keyTimes="0;0.49;0.5;1" dur="1.15s" repeatCount="indefinite"/>'
                "</rect>"
            )

    dots = "".join(
        f'<circle cx="{30 + i * 22}" cy="23" r="6" fill="{c}"/>'
        for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840"))
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" role="img" aria-label="{esc(cfg.get("name", ""))} — terminal profile">
  <style>
    text {{
      font-family: {FONT};
      font-size: {FONT_SIZE}px;
      white-space: pre;
    }}
    .chrome {{ font-family: {FONT}; font-size: 12.5px; }}
  </style>
  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{height - 1}" rx="10" fill="{BG}" stroke="{BORDER}"/>
  <path d="M0.5 {TITLE_H} V10.5 A10 10 0 0 1 10.5 0.5 H{WIDTH - 10.5} A10 10 0 0 1 {WIDTH - 0.5} 10.5 V{TITLE_H} Z" fill="{TITLEBAR}"/>
  <line x1="0.5" y1="{TITLE_H}" x2="{WIDTH - 0.5}" y2="{TITLE_H}" stroke="{BORDER}"/>
  {dots}
  <text class="chrome" x="{WIDTH / 2}" y="28" text-anchor="middle" fill="{MUTED}">{esc(ps1)}</text>
  <g>
    {"".join(body)}
  </g>
</svg>
"""


def render_divider_svg() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" width="880" height="1" viewBox="0 0 880 1" role="presentation">
  <defs>
    <linearGradient id="fade" x1="0" x2="1">
      <stop offset="0" stop-color="#30363d" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#30363d" stop-opacity="1"/>
      <stop offset="1" stop-color="#30363d" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect width="880" height="1" fill="url(#fade)"/>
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
        lang = repo.get("language") or "—"
        rows.append(
            f"| [`{md_cell(repo['name'])}`]({url}) "
            f"| {md_cell(repo.get('description', ''))} "
            f"| `{md_cell(lang)}` |"
        )

    table = "\n".join(
        [
            "| Repository | What it is | Stack |",
            "| :-- | :-- | :-- |",
            *rows,
        ]
    )

    languages = []
    for repo in repos:
        lang = repo.get("language")
        if lang and lang not in languages:
            languages.append(lang)

    count = len(repos)
    noun = "repository" if count == 1 else "repositories"
    stack = ", ".join(languages) if languages else "—"

    return (
        f'<img src="assets/divider.svg" width="880" alt="" />\n\n'
        f"{table}\n\n"
        f'<sub><code>$ stat</code> — {count} public {noun} · '
        f"{esc(stack)} · refreshed weekly by "
        f"[profile.yml](.github/workflows/profile.yml)</sub>"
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
    updated = f"{text[:start]}\n{block}\n{text[end:]}"
    README.write_text(updated, encoding="utf-8")


def main() -> None:
    cfg = load_config()
    TERMINAL_SVG.parent.mkdir(parents=True, exist_ok=True)
    TERMINAL_SVG.write_text(render_terminal_svg(cfg), encoding="utf-8")
    DIVIDER_SVG.write_text(render_divider_svg(), encoding="utf-8")
    write_readme_block(render_readme_block(cfg))
    print(f"rendered {TERMINAL_SVG.relative_to(ROOT)}")
    print(f"rendered {DIVIDER_SVG.relative_to(ROOT)}")
    print(f"updated  {README.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
