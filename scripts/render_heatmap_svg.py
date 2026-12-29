#!/usr/bin/env python3
"""
Render data/contributions.json as an animated, low-cortisol sage-emerald
contribution-graph SVG (gentle wind-wave opacity sweep across columns,
SMIL/CSS only -- safe inside GitHub <img> tags).

    python scripts/render_heatmap_svg.py [data.json] [output.svg]
"""
import datetime
import json
import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "data", "contributions.json")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "assets", "graph.svg")

BG = "#0B120F"
FRAME = "#1D3028"
MUTED = "#8FA69A"
INK = "#E8F1EC"
ACCENT = "#74C69D"
MINT = "#A8DFC1"
# level 0..4 -- serene forest-to-sage-mint ramp
LEVELS = ["#121D18", "#1B3B2D", "#2B5E46", "#4A916E", "#74C69D"]

W, H = 880, 178
CELL, GAP = 11, 3.5
PITCH = CELL + GAP
TOP = 50

data = json.load(open(SRC))
days = data["days"]
total = data["total_contributions"]

# GitHub weeks run Sunday..Saturday
first_wd = (datetime.date.fromisoformat(days[0]["date"]).weekday() + 1) % 7
n_cols = (len(days) + first_wd + 6) // 7
GRID_W = n_cols * PITCH
OFFSET = (W - GRID_W) / 2 - 2

cells = []
for i, d in enumerate(days):
    idx = i + first_wd
    col, row = idx // 7, idx % 7
    x, y = OFFSET + col * PITCH, TOP + row * PITCH
    lvl = d["level"] if 0 <= d["level"] <= 4 else 4
    # Subtle breeze-wave delay by column
    delay = (col * 0.14) % 9.0
    if lvl > 0:
        cells.append(
            f'<rect class="c" x="{x:.1f}" y="{y:.1f}" width="{CELL}" height="{CELL}" rx="2.5" '
            f'fill="{LEVELS[lvl]}" style="animation-delay:{delay:.2f}s">'
            f'<title>{d["date"]} · {d["count"]} contributions</title></rect>'
        )
    else:
        cells.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{CELL}" height="{CELL}" rx="2.5" '
            f'fill="{LEVELS[0]}"><title>{d["date"]} · {d["count"]} contributions</title></rect>'
        )

legend_x = W - 28 - 5 * (CELL + 4) - 28
legend = [f'<text x="{legend_x - 8}" y="{H - 12}" fill="{MUTED}" font-size="10" text-anchor="end">less</text>']
for i, lv in enumerate(LEVELS):
    legend.append(f'<rect x="{legend_x + i * (CELL + 4)}" y="{H - 20}" width="{CELL}" height="{CELL}" rx="2.5" fill="{lv}"/>')
legend.append(f'<text x="{legend_x + 5 * (CELL + 4) + 6}" y="{H - 12}" fill="{MUTED}" font-size="10">more</text>')

start = datetime.date.fromisoformat(data["range"]["start"]).strftime("%b %Y")
end = datetime.date.fromisoformat(data["range"]["end"]).strftime("%b %Y")

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" role="img" aria-label="GitHub contribution graph for {data["username"]}, {total} contributions in the last year">
<defs>
  <linearGradient id="gSheen" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{MINT}" stop-opacity="0"/>
    <stop offset="0.5" stop-color="{MINT}" stop-opacity="0.06"/>
    <stop offset="1" stop-color="{MINT}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="gClip"><rect width="{W}" height="{H}" rx="14"/></clipPath>
</defs>
<style>
  .c {{ animation: breeze 9s ease-in-out infinite; }}
  @keyframes breeze {{
    0%, 100% {{ opacity: 0.78; }}
    50% {{ opacity: 1; }}
  }}
  @media (prefers-reduced-motion: reduce) {{ .c {{ animation: none; opacity: 1; }} .anim {{ display: none; }} }}
</style>
<g clip-path="url(#gClip)">
<rect width="{W}" height="{H}" fill="{BG}"/>
<text x="28" y="30" fill="{MUTED}" font-size="12">$ <tspan fill="{INK}">./contributions.sh</tspan> --last-year</text>
<text x="{W-28}" y="30" fill="{ACCENT}" font-size="12" text-anchor="end">{total:,} contributions · {start} – {end}</text>
{''.join(cells)}
<rect class="anim" x="-220" y="42" width="220" height="110" fill="url(#gSheen)">
  <animate attributeName="x" from="-220" to="920" dur="14s" repeatCount="indefinite"/>
</rect>
{''.join(legend)}
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{FRAME}"/>
</g>
</svg>
'''

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    f.write(svg)
print(f"wrote {OUT} ({len(cells)} cells)")
