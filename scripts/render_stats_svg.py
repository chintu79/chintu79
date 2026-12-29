#!/usr/bin/env python3
"""
Render data/contributions.json as a calm sage-emerald animated stats card SVG
(current/longest streak, yearly total, active days). SMIL/CSS only.

    python scripts/render_stats_svg.py [data.json] [output.svg]
"""
import datetime
import json
import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "data", "contributions.json")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "assets", "pulse.svg")

BG = "#0B120F"
TILE = "#101A16"
FRAME = "#1D3028"
MUTED = "#8FA69A"
INK = "#E8F1EC"
MOSS = "#4D9471"
SAGE = "#74C69D"
MINT = "#A8DFC1"

W, H = 880, 198
PAD = 20
TITLEBAR_H = 40
BAR_W = 4
GAP = 14
TILE_W = (W - PAD * 2 - GAP * 3) / 4
TILE_H = 108
TILES_TOP = TITLEBAR_H + 15

data = json.load(open(SRC))
cur, lng = data["current_streak"], data["longest_streak"]
n_days = len(data["days"])

def span(s):
    if not s["length"]:
        return "—"
    f = lambda d: datetime.date.fromisoformat(d).strftime("%b %-d")
    return f'{f(s["start"])} – {f(s["end"])}'

tiles = [
    ("current streak", str(cur["length"]), "days", span(cur), SAGE),
    ("longest streak", str(lng["length"]), "days", span(lng), INK),
    ("contributions", f'{data["total_contributions"]:,}', "in last 365d", f'best day: {data["best_day"]["count"]} · {datetime.date.fromisoformat(data["best_day"]["date"]).strftime("%b %-d")}', MINT),
    ("active days", str(data["active_days"]), f'/ {n_days}', f'{data["avg_per_active_day"]} avg per active day', INK),
]

parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" role="img" aria-label="GitHub stats: {cur["length"]}-day current streak, {lng["length"]}-day longest streak, {data["total_contributions"]} contributions in the last year">',
    '<defs>',
    f'<linearGradient id="pSheen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{MINT}" stop-opacity="0"/><stop offset="0.5" stop-color="{MINT}" stop-opacity="0.06"/><stop offset="1" stop-color="{MINT}" stop-opacity="0"/></linearGradient>',
    f'<clipPath id="pClip"><rect width="{W}" height="{H}" rx="14"/></clipPath>',
    '</defs>',
    '<style>@media (prefers-reduced-motion: reduce){.anim{display:none}}</style>',
    '<g clip-path="url(#pClip)">',
    f'<rect width="{W}" height="{H}" fill="{BG}"/>',
    f'<line x1="0" y1="{TITLEBAR_H}" x2="{W}" y2="{TITLEBAR_H}" stroke="#182721"/>',
]
for i, dot in enumerate(["#21382E", "#325947", MOSS]):
    parts.append(f'<circle cx="{PAD + 4 + i * 14}" cy="{TITLEBAR_H / 2}" r="3.8" fill="{dot}"/>')
parts.append(f'<text x="{W / 2}" y="{TITLEBAR_H / 2 + 4}" fill="{MUTED}" font-size="11.5" text-anchor="middle">pulse</text>')
parts.append(f'<circle cx="{W - 76}" cy="{TITLEBAR_H / 2}" r="2.8" fill="{SAGE}"><animate attributeName="opacity" values="0.4;1;0.4" dur="5s" repeatCount="indefinite"/></circle>')
parts.append(f'<text x="{W - 66}" y="{TITLEBAR_H / 2 + 3.5}" fill="{SAGE}" font-size="10">daily</text>')

for i, (label, value, unit, caption, accent) in enumerate(tiles):
    x = PAD + i * (TILE_W + GAP)
    delay = i * 1.1
    parts.append('<g>')
    parts.append(f'<rect x="{x:.1f}" y="{TILES_TOP}" width="{TILE_W:.1f}" height="{TILE_H}" rx="10" fill="{TILE}" stroke="{FRAME}"/>')
    parts.append(
        f'<rect x="{x:.1f}" y="{TILES_TOP + 14}" width="{BAR_W}" height="{TILE_H - 28}" rx="2" fill="{accent}" opacity="0.65">'
        f'<animate attributeName="opacity" values="0.45;0.95;0.45" dur="6.5s" begin="{delay:.1f}s" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" repeatCount="indefinite"/></rect>'
    )
    parts.append(f'<text x="{x + 18:.1f}" y="{TILES_TOP + 28}" fill="{MUTED}" font-size="10.5" letter-spacing="1.2">{label.upper()}</text>')
    parts.append(f'<text x="{x + 18:.1f}" y="{TILES_TOP + 69}" fill="{accent}" font-size="33" font-weight="700">{value}<tspan fill="{MUTED}" font-size="11.5" font-weight="400" dx="6">{unit}</tspan></text>')
    parts.append(f'<text x="{x + 18:.1f}" y="{TILES_TOP + 92}" fill="{MUTED}" font-size="10">{caption}</text>')
    parts.append('</g>')

parts.append(f'<rect class="anim" x="-280" y="{TITLEBAR_H}" width="260" height="{H - TITLEBAR_H}" fill="url(#pSheen)" transform="skewX(-18)"><animate attributeName="x" from="-300" to="1180" dur="14s" repeatCount="indefinite"/></rect>')
parts.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{FRAME}"/>')
parts.append('</g></svg>')

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    f.write("".join(parts))
print(f"wrote {OUT}")
