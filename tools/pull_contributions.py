#!/usr/bin/env python3
"""Fetch and summarize the public GitHub contribution calendar."""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from lxml import html


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "contributions.json"
USERNAME = "Abiyes-Stack"
URL = f"https://github.com/users/{USERNAME}/contributions"
COUNT_PATTERN = re.compile(r"(?:(\d+) contribution|No contributions)")


def fetch_calendar() -> str:
    import httpx

    response = httpx.get(
        URL,
        headers={"User-Agent": "Abiyes-Stack-profile-graph/1.0"},
        follow_redirects=True,
        timeout=30,
    )
    response.raise_for_status()
    return response.text


def parse_days(markup: str) -> list[dict[str, object]]:
    document = html.fromstring(markup)
    tooltips = {
        item.get("for"): " ".join("".join(item.itertext()).split())
        for item in document.xpath("//tool-tip[@for]")
    }
    days = []
    for cell in document.xpath("//td[contains(concat(' ', normalize-space(@class), ' '), ' ContributionCalendar-day ')]"):
        iso_date = cell.get("data-date")
        if not iso_date:
            continue
        tooltip = tooltips.get(cell.get("id"), "")
        match = COUNT_PATTERN.search(tooltip)
        count = int(match.group(1)) if match and match.group(1) else 0
        days.append(
            {
                "date": iso_date,
                "count": count,
                "level": int(cell.get("data-level", "0")),
            }
        )
    if not days:
        raise RuntimeError("GitHub contribution cells were not found; the source markup may have changed")
    return sorted(days, key=lambda item: str(item["date"]))


def calculate_stats(days: list[dict[str, object]]) -> dict[str, object]:
    counts = {date.fromisoformat(str(day["date"])): int(day["count"]) for day in days}
    ordered_dates = sorted(counts)
    total = sum(counts.values())
    active_days = sum(value > 0 for value in counts.values())

    longest = 0
    run = 0
    for day in ordered_dates:
        if counts[day] > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0

    cursor = ordered_dates[-1]
    if counts[cursor] == 0:
        cursor -= timedelta(days=1)
    current = 0
    while counts.get(cursor, 0) > 0:
        current += 1
        cursor -= timedelta(days=1)

    weekday_totals: dict[str, int] = defaultdict(int)
    for day, count in counts.items():
        weekday_totals[day.strftime("%A")] += count
    busiest_day = max(weekday_totals, key=weekday_totals.get) if total else "None yet"

    return {
        "total": total,
        "active_days": active_days,
        "current_streak": current,
        "longest_streak": longest,
        "busiest_day": busiest_day,
        "weekday_totals": dict(weekday_totals),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-html", type=Path, help="parse a saved GitHub fragment instead of downloading")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()

    markup = args.input_html.read_text(encoding="utf-8") if args.input_html else fetch_calendar()
    days = parse_days(markup)
    payload = {
        "username": USERNAME,
        "source": URL,
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "range": {"from": days[0]["date"], "to": days[-1]["date"]},
        "stats": calculate_stats(days),
        "days": days,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {args.output} ({payload['stats']['total']} contributions)")


if __name__ == "__main__":
    main()
