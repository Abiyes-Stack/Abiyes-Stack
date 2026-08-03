#!/usr/bin/env python3
"""Render Samuel's terminal-style profile information panel."""

from __future__ import annotations

import html
import os
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = Path(os.environ.get("OUTPUT", ROOT / "sysinfo.svg"))
WIDTH = 470
HEIGHT = 470

ROWS = [
    ("role", "Financial Analyst"),
    ("focus", "FP&A · forecasting & variance"),
    ("degree", "BBA Accounting · U. of Arkansas"),
    ("stack", "SQL · Python · Power BI · Excel"),
    ("systems", "Oracle Fusion ERP"),
    ("now", "Revenue variance decomposition"),
    ("cert", "PL-300 · sitting Oct 2026"),
]


def render() -> None:
    preview = os.environ.get("PREVIEW") == "1"
    groups = []
    for index, (label, value) in enumerate(ROWS):
        y = 117 + index * 43
        animation = "" if preview else (
            f'<animate attributeName="opacity" from="0" to="1" begin="{0.35 + index * 0.18:.2f}s" dur="0.28s" fill="freeze" />'
        )
        groups.append(
            f'<g opacity="{1 if preview else 0}">{animation}'
            f'<text x="28" y="{y}" fill="#64748b" font-size="11">{html.escape(label)}</text>'
            f'<text x="126" y="{y}" fill="#e2e8f0" font-size="12">{html.escape(value)}</text>'
            f'<path d="M28 {y + 13}H442" stroke="#172238" /></g>'
        )

    cursor_animation = "" if preview else '<animate attributeName="opacity" values="1;0;1" dur="1s" begin="1.8s" repeatCount="indefinite" />'
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">
  <title id="title">Samuel Manson system information</title>
  <desc id="desc">A terminal panel listing Samuel's financial analysis focus, tools, project work, and certification.</desc>
  <rect x="1" y="1" width="{WIDTH - 2}" height="{HEIGHT - 2}" rx="12" fill="#0b1220" stroke="#22324e" stroke-width="2" />
  <path d="M1 39H{WIDTH - 1}" stroke="#22324e" />
  <circle cx="18" cy="20" r="5" fill="#fb7185" />
  <circle cx="36" cy="20" r="5" fill="#fbbf24" />
  <circle cx="54" cy="20" r="5" fill="#34d399" />
  <text x="235" y="24" text-anchor="middle" fill="#64748b" font-family="monospace" font-size="11">samuel@github:~</text>
  <g font-family="monospace">
    <text x="28" y="73" fill="#67e8f9" font-size="12">samuel@github</text>
    <text x="126" y="73" fill="#64748b" font-size="12">$ whoami --verbose</text>
    <path d="M28 89H442" stroke="#22324e" />
    {''.join(groups)}
    <text x="28" y="431" fill="#67e8f9" font-size="11">status</text>
    <text x="126" y="431" fill="#e2e8f0" font-size="11">open to financial analyst roles</text>
    <rect x="332" y="421" width="7" height="12" fill="#67e8f9">{cursor_animation}</rect>
  </g>
</svg>
'''
    OUTPUT.write_text(svg, encoding="utf-8")
    print(f"wrote {OUTPUT}")


if __name__ == "__main__":
    render()
