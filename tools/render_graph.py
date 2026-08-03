#!/usr/bin/env python3
"""Render the saved contribution calendar as a self-animating SVG."""

from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets" / "contributions.json"
OUTPUT = Path(os.environ.get("OUTPUT", ROOT / "graph.svg"))
WIDTH = 900
HEIGHT = 250
LEFT = 58
TOP = 66
CELL = 11
GAP = 4
LEVELS = ["#172238", "#164e63", "#0891b2", "#22d3ee", "#a5f3fc"]


def plural(value: int, word: str) -> str:
    return f"{value} {word}{'' if value == 1 else 's'}"


def render() -> None:
    preview = os.environ.get("PREVIEW") == "1"
    payload = json.loads(SOURCE.read_text(encoding="utf-8"))
    days = payload["days"]
    stats = payload["stats"]
    first = date.fromisoformat(days[0]["date"])

    squares = []
    month_positions: dict[tuple[int, int], int] = {}
    for item in days:
        current = date.fromisoformat(item["date"])
        offset = (current - first).days
        week = offset // 7
        weekday = (current.weekday() + 1) % 7
        x = LEFT + week * (CELL + GAP)
        y = TOP + weekday * (CELL + GAP)
        level = max(0, min(4, int(item["level"])))
        opacity = "1" if preview else "0"
        animation = "" if preview else (
            f'<animate attributeName="opacity" from="0" to="1" begin="{week * 0.026:.3f}s" dur="0.30s" fill="freeze" />'
        )
        squares.append(
            f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2.5" fill="{LEVELS[level]}" opacity="{opacity}">'
            f'<title>{item["date"]}: {plural(int(item["count"]), "contribution")}</title>{animation}</rect>'
        )
        if current.day <= 7:
            month_positions.setdefault((current.year, current.month), week)

    labels = []
    last_x = -100
    for (year, month), week in sorted(month_positions.items()):
        x = LEFT + week * (CELL + GAP)
        if x - last_x < 34:
            continue
        name = date(year, month, 1).strftime("%b")
        labels.append(f'<text x="{x}" y="53" fill="#64748b" font-size="10">{name}</text>')
        last_x = x

    day_labels = []
    for label, row in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
        y = TOP + row * (CELL + GAP) + 9
        day_labels.append(f'<text x="20" y="{y}" fill="#64748b" font-size="9">{label}</text>')

    summary = (
        f'{plural(int(stats["total"]), "contribution")}  ·  '
        f'{plural(int(stats["active_days"]), "active day")}  ·  '
        f'longest streak {plural(int(stats["longest_streak"]), "day")}'
    )
    busiest = f'busiest day: {stats["busiest_day"]}  ·  refreshed {payload["generated_at"][:10]}'
    legend = "".join(
        f'<rect x="{744 + index * 17}" y="214" width="11" height="11" rx="2.5" fill="{color}" />'
        for index, color in enumerate(LEVELS)
    )
    cursor_animation = "" if preview else '<animate attributeName="opacity" values="1;0;1" dur="1s" begin="1.7s" repeatCount="indefinite" />'

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">
  <title id="title">Samuel Manson's GitHub contribution graph</title>
  <desc id="desc">A rolling year of GitHub contributions, animated from left to right and refreshed daily.</desc>
  <rect x="1" y="1" width="{WIDTH - 2}" height="{HEIGHT - 2}" rx="12" fill="#0b1220" stroke="#22324e" stroke-width="2" />
  <path d="M1 35H{WIDTH - 1}" stroke="#22324e" />
  <circle cx="18" cy="18" r="5" fill="#fb7185" />
  <circle cx="36" cy="18" r="5" fill="#fbbf24" />
  <circle cx="54" cy="18" r="5" fill="#34d399" />
  <g font-family="monospace">
    <text x="450" y="22" text-anchor="middle" fill="#64748b" font-size="11">git://Abiyes-Stack/contributions</text>
    {''.join(labels)}
    {''.join(day_labels)}
    {''.join(squares)}
    <path d="M20 187H880" stroke="#22324e" />
    <text x="24" y="207" fill="#e2e8f0" font-size="11">{summary}</text>
    <text x="24" y="225" fill="#64748b" font-size="10">{busiest}</text>
    <text x="716" y="223" fill="#64748b" font-size="9" text-anchor="end">less</text>
    {legend}
    <text x="850" y="223" fill="#64748b" font-size="9">more</text>
    <rect x="870" y="207" width="7" height="12" fill="#67e8f9">{cursor_animation}</rect>
  </g>
</svg>
'''
    OUTPUT.write_text(svg, encoding="utf-8")
    print(f"wrote {OUTPUT}")


if __name__ == "__main__":
    render()
