"""Build the profile README artwork (hero + stack panels, dark and light).

Fonts are subset to the glyphs the artwork uses and embedded as WOFF2, so the
SVGs render the same in every browser without loading anything from outside.

Usage:
    py -3 scripts/build_assets.py <fonts_dir>

<fonts_dir> must contain Anton.ttf, Jakarta.ttf (Plus Jakarta Sans, variable)
and JBMono.ttf (JetBrains Mono, variable), all from github.com/google/fonts (OFL).
"""

from __future__ import annotations

import base64
import io
import sys
from dataclasses import dataclass
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

HANDLE_LINE = "RAZEX4777  ·  SÉTIF, ALGERIA  ·  36.19°N 5.41°E"
FULL_NAME = "Gasmi Messaoud Abd El Moumene"
ROLE_LINE = "Full-stack developer  ·  AI agents  ·  MCP servers  ·  Arabic-first web apps"
PROMPT = "$ now shipping"
PHRASES = [
    "agents that answer real customers on WhatsApp & Messenger",
    "MCP servers that give models eyes, hands and a browser",
    "RTL storefronts and dashboards that feel native in Arabic",
]
STACK = [
    ("Frontend", ["Next & React", "TypeScript", "Tailwind CSS", "GSAP & Motion", "Vite"]),
    ("Backend & data", ["Node", "Supabase & PostgreSQL", "Firebase", "Laravel / PHP", "REST & webhooks"]),
    ("AI & automation", ["AI agents", "MCP servers", "Gemini & OpenAI APIs", "n8n", "Python"]),
    ("Mobile & desktop", ["Flutter", "C++", "Python desktop apps", "Vercel", "GitHub Actions"]),
]


@dataclass(frozen=True)
class Theme:
    name: str
    bg: str
    text: str
    muted: str
    accent: str
    grid_opacity: float
    glow_opacity: float


DARK = Theme("dark", "#0A0C0B", "#F2F5EE", "#9BA39A", "#C6F432", 0.07, 0.22)
LIGHT = Theme("light", "#F7F8F3", "#0E110F", "#566055", "#4E7A0B", 0.10, 0.16)

MONO_SIZE = 18
MONO_ADVANCE = 0.6  # JetBrains Mono advance width per em


def font_face(path: Path, family: str, text: str, weight: int | None = None) -> str:
    font = TTFont(path)
    if "fvar" in font and weight is not None:
        font = instancer.instantiateVariableFont(font, {"wght": weight})
    options = subset.Options()
    options.flavor = "woff2"
    options.layout_features = ["kern", "liga"]
    subsetter = subset.Subsetter(options)
    subsetter.populate(text=text)
    subsetter.subset(font)
    buffer = io.BytesIO()
    font.flavor = "woff2"
    font.save(buffer)
    data = base64.b64encode(buffer.getvalue()).decode("ascii")
    return (
        f"@font-face{{font-family:'{family}';"
        f"src:url(data:font/woff2;base64,{data}) format('woff2');}}"
    )


def esc(value: str) -> str:
    return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def all_text() -> str:
    parts = [HANDLE_LINE, FULL_NAME, ROLE_LINE, PROMPT, "RAZEX", "WHAT I BUILD WITH", "AGENTS WEB MCP"]
    parts += PHRASES
    for heading, items in STACK:
        parts.append(heading)
        parts += items
    return "".join(parts) + "0123456789 "


CYCLE_SECONDS = 12


def typing_keyframes(index: int, chars: int, travel: float) -> str:
    """Keyframes for one phrase: hidden, typed in steps, held with a blinking caret, hidden."""
    slot = 100 / len(PHRASES)
    start = index * slot
    typed = start + slot * 0.45
    end = start + slot * 0.94
    steps = f"steps({chars},end)"
    hold = "animation-timing-function:step-end"
    at_end = f"transform:translateX({travel:.1f}px)"
    blinks = "".join(
        f"{typed + offset:.2f}%{{opacity:{opacity};{at_end};{hold}}}"
        for offset, opacity in ((3, 0), (6, 1), (9, 0), (12, 1))
    )
    idle = f"0%{{opacity:0;transform:translateX(0);{hold}}}" if start > 0 else ""
    return (
        f"@keyframes type{index}{{0%,{start:.2f}%{{transform:scaleX(0);animation-timing-function:{steps}}}"
        f"{typed:.2f}%{{transform:scaleX(1);{hold}}}{end:.2f}%{{transform:scaleX(1);{hold}}}"
        f"{end + 0.01:.2f}%,100%{{transform:scaleX(0)}}}}"
        f"@keyframes caret{index}{{{idle}"
        f"{start:.2f}%{{opacity:1;transform:translateX(0);animation-timing-function:{steps}}}"
        f"{typed:.2f}%{{opacity:1;{at_end};{hold}}}{blinks}"
        f"{end:.2f}%{{opacity:0;{at_end};{hold}}}100%{{opacity:0;{at_end}}}}}"
    )


def hero_svg(theme: Theme, faces: str) -> str:
    phrase_x = 64 + len(PROMPT + "  ") * MONO_SIZE * MONO_ADVANCE
    groups = []
    keyframes = []
    for index, phrase in enumerate(PHRASES):
        width = len(phrase) * MONO_SIZE * MONO_ADVANCE
        keyframes.append(typing_keyframes(index, len(phrase), width + 3))
        groups.append(
            f"""
    <clipPath id="clip{index}"><rect class="reveal" style="animation-name:type{index}" x="{phrase_x:.1f}" y="350" width="{width + 2:.1f}" height="32"/></clipPath>
    <g class="phrase p{index}">
      <text x="{phrase_x:.1f}" y="372" class="mono body" font-size="{MONO_SIZE}" clip-path="url(#clip{index})">{esc(phrase)}</text>
      <rect class="caret" style="animation-name:caret{index}" x="{phrase_x:.1f}" y="356" width="9" height="21"/>
    </g>"""
        )
    phrases_markup = "".join(groups)
    typing_css = "".join(keyframes)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="440" viewBox="0 0 1200 440" role="img" aria-labelledby="title desc">
  <title id="title">Razex, Gasmi Messaoud Abd El Moumene</title>
  <desc id="desc">Full-stack developer from Sétif, Algeria, building AI agents, MCP servers and Arabic-first web apps.</desc>
  <defs>
    <style>
      {faces}
      .display{{font-family:'Anton',Impact,sans-serif;fill:{theme.text};letter-spacing:2px}}
      .strong{{font-family:'Jakarta700','Segoe UI',sans-serif;fill:{theme.text}}}
      .soft{{font-family:'Jakarta500','Segoe UI',sans-serif;fill:{theme.muted}}}
      .mono{{font-family:'JBMono',Consolas,monospace}}
      .label{{fill:{theme.muted};letter-spacing:3px}}
      .body{{fill:{theme.text}}}
      .prompt{{fill:{theme.accent}}}
      .accent{{fill:{theme.accent}}}
      .orbit{{fill:none;stroke:{theme.accent};stroke-opacity:.28}}
      .bar{{transform-box:fill-box;transform-origin:left center;animation:grow 1.1s cubic-bezier(.22,1,.36,1) .3s both}}
      .pulse{{transform-box:fill-box;transform-origin:center;animation:pulse 2.4s ease-out infinite}}
      .spin{{transform-origin:1010px 196px;animation:spin 18s linear infinite}}
      .spin.slow{{animation-duration:30s;animation-direction:reverse}}
      .reveal{{transform-box:fill-box;transform-origin:left center;animation-duration:{CYCLE_SECONDS}s;animation-iteration-count:infinite;animation-fill-mode:both}}
      .caret{{fill:{theme.accent};transform-box:view-box;animation-duration:{CYCLE_SECONDS}s;animation-iteration-count:infinite;animation-fill-mode:both}}
      @keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
      @keyframes pulse{{0%{{transform:scale(1);opacity:.55}}100%{{transform:scale(3.2);opacity:0}}}}
      @keyframes spin{{to{{transform:rotate(360deg)}}}}
      {typing_css}
      @media (prefers-reduced-motion: reduce){{
        *{{animation:none!important}}
        .phrase.p1,.phrase.p2,.caret{{display:none}}
        .reveal{{transform:none}}
      }}
    </style>
    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M40 0H0V40" fill="none" stroke="{theme.accent}" stroke-opacity="{theme.grid_opacity}" stroke-width="1"/>
    </pattern>
    <radialGradient id="glow" cx="0.12" cy="1" r="0.75">
      <stop offset="0" stop-color="{theme.accent}" stop-opacity="{theme.glow_opacity}"/>
      <stop offset="1" stop-color="{theme.accent}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="fade" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{theme.bg}" stop-opacity="0"/>
      <stop offset="1" stop-color="{theme.bg}" stop-opacity="1"/>
    </linearGradient>
    <filter id="grain" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/>
      <feColorMatrix values="0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 .05 0"/>
    </filter>
  </defs>

  <rect width="1200" height="440" fill="{theme.bg}"/>
  <rect width="1200" height="440" fill="url(#grid)"/>
  <rect width="1200" height="440" fill="url(#glow)"/>
  <rect x="700" width="500" height="440" fill="url(#fade)" opacity=".55"/>
  <rect width="1200" height="440" filter="url(#grain)"/>

  <circle class="accent" cx="70" cy="66" r="4.5"/>
  <circle class="accent pulse" cx="70" cy="66" r="4.5"/>
  <text x="86" y="71" class="mono label" font-size="14">{esc(HANDLE_LINE)}</text>

  <text x="58" y="236" class="display" font-size="164">RAZEX</text>
  <rect class="accent bar" x="64" y="252" width="132" height="6"/>
  <text x="64" y="294" class="strong" font-size="26">{esc(FULL_NAME)}</text>
  <text x="64" y="328" class="soft" font-size="19">{esc(ROLE_LINE)}</text>

  <text x="64" y="372" class="mono prompt" font-size="{MONO_SIZE}">{esc(PROMPT)}</text>{phrases_markup}

  <g aria-hidden="true">
    <circle class="orbit" cx="1010" cy="196" r="62"/>
    <ellipse class="orbit" cx="1010" cy="196" rx="132" ry="132" stroke-dasharray="2 9"/>
    <g class="spin">
      <circle class="accent" cx="1072" cy="196" r="6"/>
      <circle class="accent" cx="948" cy="196" r="3.5" opacity=".6"/>
    </g>
    <g class="spin slow">
      <circle class="accent" cx="1010" cy="64" r="5"/>
      <circle class="accent" cx="1124" cy="262" r="3.5" opacity=".7"/>
      <circle class="accent" cx="896" cy="262" r="2.5" opacity=".5"/>
    </g>
    <text x="1104" y="92" class="mono label" font-size="12">AGENTS</text>
    <text x="864" y="200" class="mono label" font-size="12" text-anchor="end">WEB</text>
    <text x="1110" y="332" class="mono label" font-size="12">MCP</text>
    <circle class="accent" cx="1010" cy="196" r="16"/>
    <circle class="accent pulse" cx="1010" cy="196" r="16"/>
  </g>

  <rect x="64" y="410" width="1072" height="1" class="accent" opacity=".18"/>
</svg>
"""


def stack_svg(theme: Theme, faces: str) -> str:
    columns = []
    for col, (heading, items) in enumerate(STACK):
        x = 64 + col * 272
        rows = []
        for row, item in enumerate(items):
            y = 128 + row * 32
            delay = 0.15 + col * 0.12 + row * 0.06
            rows.append(
                f'<g class="item" style="animation-delay:{delay:.2f}s">'
                f'<rect class="accent" x="{x}" y="{y - 9}" width="8" height="2"/>'
                f'<text x="{x + 18}" y="{y - 3}" class="soft" font-size="16">{esc(item)}</text></g>'
            )
        columns.append(
            f'<text x="{x}" y="92" class="strong" font-size="19">{esc(heading)}</text>' + "".join(rows)
        )
    body = "\n  ".join(columns)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="300" viewBox="0 0 1200 300" role="img" aria-labelledby="title desc">
  <title id="title">What I build with</title>
  <desc id="desc">Frontend: Next, React, TypeScript, Tailwind CSS, GSAP and Motion, Vite. Backend and data: Node, Supabase and PostgreSQL, Firebase, Laravel and PHP, REST and webhooks. AI and automation: AI agents, MCP servers, Gemini and OpenAI APIs, n8n, Python. Mobile and desktop: Flutter, C++, Python desktop apps, Vercel, GitHub Actions.</desc>
  <defs>
    <style>
      {faces}
      .strong{{font-family:'Jakarta700','Segoe UI',sans-serif;fill:{theme.text}}}
      .soft{{font-family:'Jakarta500','Segoe UI',sans-serif;fill:{theme.muted}}}
      .mono{{font-family:'JBMono',Consolas,monospace;fill:{theme.muted};letter-spacing:3px}}
      .accent{{fill:{theme.accent}}}
      .item{{opacity:0;animation:rise .6s cubic-bezier(.22,1,.36,1) both}}
      @keyframes rise{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
      @media (prefers-reduced-motion: reduce){{.item{{animation:none;opacity:1}}}}
    </style>
  </defs>
  <rect width="1200" height="300" fill="{theme.bg}"/>
  <text x="64" y="44" class="mono" font-size="14">WHAT I BUILD WITH</text>
  <rect x="64" y="58" width="1072" height="1" class="accent" opacity=".2"/>
  {body}
</svg>
"""


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    fonts = Path(sys.argv[1])
    text = all_text()
    faces = "".join(
        [
            font_face(fonts / "Anton.ttf", "Anton", "RAZEX"),
            font_face(fonts / "Jakarta.ttf", "Jakarta700", text, 700),
            font_face(fonts / "Jakarta.ttf", "Jakarta500", text, 500),
            font_face(fonts / "JBMono.ttf", "JBMono", text, 500),
        ]
    )
    ASSETS.mkdir(exist_ok=True)
    for theme in (DARK, LIGHT):
        (ASSETS / f"hero-{theme.name}.svg").write_text(hero_svg(theme, faces), encoding="utf-8")
        (ASSETS / f"stack-{theme.name}.svg").write_text(stack_svg(theme, faces), encoding="utf-8")
    for path in sorted(ASSETS.glob("*.svg")):
        print(f"{path.name}: {path.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()
