#!/usr/bin/env python3
"""Generate dynamic GitHub profile panels (panel-stats.svg, panel-contributions.svg).

Uses the GitHub GraphQL API with GH_TOKEN, or built-in sample data with --sample.
Pure Python standard library; reuses scripts/pixel_font.py.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import random
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
sys.path.insert(0, str(Path(__file__).resolve().parent))

from pixel_font import measure_text, render_panel_svg, text_to_path  # noqa: E402

USERNAME = "sarkar-akash"
API_URL = "https://api.github.com/graphql"

LEVEL_COLORS = {
    "NONE": "#14161D",
    "FIRST_QUARTILE": "#2F323C",
    "SECOND_QUARTILE": "#5D616D",
    "THIRD_QUARTILE": "#A3A8B5",
    "FOURTH_QUARTILE": "#FFFFFF",
}

MONTH_NAMES = [
    "JAN", "FEB", "MAR", "APR", "MAY", "JUN",
    "JUL", "AUG", "SEP", "OCT", "NOV", "DEC",
]

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    followers {
      totalCount
    }
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100) {
      totalCount
      nodes {
        stargazerCount
      }
      pageInfo {
        hasNextPage
        endCursor
      }
    }
    pullRequests {
      totalCount
    }
    issues {
      totalCount
    }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
            weekday
            contributionLevel
          }
        }
      }
    }
  }
}
"""

REPOS_PAGE_QUERY = """
query($login: String!, $after: String!) {
  user(login: $login) {
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100, after: $after) {
      nodes {
        stargazerCount
      }
      pageInfo {
        hasNextPage
        endCursor
      }
    }
  }
}
"""


def _graphql_request(token: str, query: str, variables: dict) -> dict:
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "sarkar-akash-profile-panels",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub GraphQL HTTP {exc.code}: {body}") from exc
    if data.get("errors"):
        raise RuntimeError(f"GitHub GraphQL errors: {data['errors']}")
    return data["data"]


def fetch_github_data(username: str, token: str) -> dict:
    data = _graphql_request(token, GRAPHQL_QUERY, {"login": username})
    user = data.get("user")
    if not user:
        raise RuntimeError(f"GitHub user {username!r} not found.")

    repos = user["repositories"]
    stars = sum(n["stargazerCount"] for n in repos["nodes"])
    page_info = repos["pageInfo"]
    while page_info.get("hasNextPage"):
        more = _graphql_request(
            token, REPOS_PAGE_QUERY, {"login": username, "after": page_info["endCursor"]}
        )
        rpage = more["user"]["repositories"]
        stars += sum(n["stargazerCount"] for n in rpage["nodes"])
        page_info = rpage["pageInfo"]

    contrib = user["contributionsCollection"]
    commits = contrib["totalCommitContributions"] + contrib.get("restrictedContributionsCount", 0)
    calendar = contrib["contributionCalendar"]

    return {
        "stars": stars,
        "commits": commits,
        "pull_requests": user["pullRequests"]["totalCount"],
        "issues": user["issues"]["totalCount"],
        "repositories": repos["totalCount"],
        "followers": user["followers"]["totalCount"],
        "total_contributions": calendar["totalContributions"],
        "weeks": calendar["weeks"],
    }


def build_sample_data() -> dict:
    """Realistic offline sample data so SVGs render cleanly before the Action runs."""
    rng = random.Random(202612)
    today = dt.date(2026, 12, 20)
    # Start on the Sunday 52 full weeks ago so we get 53 columns with a partial final week
    days_since_sun = (today.weekday() + 1) % 7
    current_sunday = today - dt.timedelta(days=days_since_sun)
    start_date = current_sunday - dt.timedelta(weeks=52)

    weeks = []
    total = 0
    d = start_date
    for _ in range(53):
        days = []
        for wd in range(7):
            if d > today:
                break
            # Realistic rhythm: weekday bursts, occasional streaks, calm weekends
            streak_wave = 0.35 + 0.65 * (0.5 + 0.5 * ((d.timetuple().tm_yday % 47) / 47.0))
            weekend_factor = 0.6 if wd in (0, 6) else 1.0
            roll = rng.random() * streak_wave * weekend_factor
            if roll < 0.24:
                cnt, lvl = 0, "NONE"
            elif roll < 0.52:
                cnt, lvl = rng.randint(1, 3), "FIRST_QUARTILE"
            elif roll < 0.74:
                cnt, lvl = rng.randint(4, 7), "SECOND_QUARTILE"
            elif roll < 0.90:
                cnt, lvl = rng.randint(8, 12), "THIRD_QUARTILE"
            else:
                cnt, lvl = rng.randint(13, 21), "FOURTH_QUARTILE"
            total += cnt
            days.append(
                {
                    "contributionCount": cnt,
                    "date": d.isoformat(),
                    "weekday": wd,
                    "contributionLevel": lvl,
                }
            )
            d += dt.timedelta(days=1)
        if days:
            weeks.append({"contributionDays": days})

    return {
        "stars": 142,
        "commits": 864,
        "pull_requests": 37,
        "issues": 19,
        "repositories": 28,
        "followers": 94,
        "total_contributions": total,
        "weeks": weeks,
    }


def _fmt_num(n: int) -> str:
    return f"{n:,}"


def render_stats_panel(data: dict) -> str:
    W, H = 900, 272
    icon_svg = (
        '<line x1="34" y1="40" x2="54" y2="40"/>'
        '<line x1="37" y1="40" x2="37" y2="33"/>'
        '<line x1="44" y1="40" x2="44" y2="24"/>'
        '<line x1="51" y1="40" x2="51" y2="29"/>'
    )

    items = [
        ("STARS", _fmt_num(data["stars"])),
        ("COMMITS THIS YEAR", _fmt_num(data["commits"])),
        ("PULL REQUESTS", _fmt_num(data["pull_requests"])),
        ("ISSUES", _fmt_num(data["issues"])),
        ("REPOSITORIES", _fmt_num(data["repositories"])),
        ("FOLLOWERS", _fmt_num(data["followers"])),
    ]

    pad_x = 34
    pad_top = 88
    gap = 18
    cols, rows = 3, 2
    card_w = (W - pad_x * 2 - gap * (cols - 1)) // cols  # 265
    card_h = 74

    cells = []
    for idx, (label, value) in enumerate(items):
        col = idx % cols
        row = idx // cols
        cx = pad_x + col * (card_w + gap)
        cy = pad_top + row * (card_h + 14)

        val_d, _ = text_to_path(value, cx + 18, cy + 16, scale=4)
        lbl_d, _ = text_to_path(label, cx + 18, cy + 51, scale=1.5)

        cells.append(
            f'<rect x="{cx}" y="{cy}" width="{card_w}" height="{card_h}" rx="12" '
            'fill="#0B0B0F" stroke="#262B38" stroke-width="1"/>'
            f'<path d="{val_d}" fill="#FFFFFF" shape-rendering="crispEdges"/>'
            f'<path d="{lbl_d}" fill="#9097A5" shape-rendering="crispEdges"/>'
        )

    body = f'\n  <g>{"".join(cells)}</g>'
    keepout = [(24, 76, W - 24, H - 14)]

    return render_panel_svg(
        width=W,
        height=H,
        title="GITHUB STATS",
        header_icon_svg=icon_svg,
        body_svg=body,
        star_seed=197502,
        star_count=56,
        star_keepout=keepout,
        twinkle_max=8,
    )


def render_contributions_panel(data: dict) -> str:
    W, H = 900, 236
    # Calendar / grid icon centered at (44, 32)
    icon_svg = (
        '<rect x="35" y="23" width="18" height="18" rx="3"/>'
        '<line x1="35" y1="29" x2="53" y2="29"/>'
        '<line x1="41" y1="29" x2="41" y2="41"/>'
        '<line x1="47" y1="29" x2="47" y2="41"/>'
        '<line x1="35" y1="35" x2="53" y2="35"/>'
    )

    total_str = f"{_fmt_num(data['total_contributions'])} IN THE LAST YEAR"
    right_scale = 2
    right_w = measure_text(total_str, scale=right_scale)
    right_x = W - 28 - right_w
    right_y = 25
    right_d, _ = text_to_path(total_str, right_x, right_y, scale=right_scale)
    header_right_svg = f'\n  <path d="{right_d}" fill="#B8C0CC" shape-rendering="crispEdges"/>'

    # Grid geometry: 53 weeks x 7 days, 11px cells, 3px gap -> pitch = 14px
    # Grid width = 53 * 14 - 3 = 739px; left day labels ~52px
    cell = 11
    gap = 3
    pitch = cell + gap  # 14
    grid_x = 92
    grid_y = 104
    grid_w = 53 * pitch - gap  # 739

    weeks = data["weeks"][-53:]

    # Month labels along the top (first column where month changes)
    month_starts: list[tuple[int, str]] = []
    last_month = None
    for wi, week in enumerate(weeks):
        days = week.get("contributionDays", [])
        if not days:
            continue
        m_idx = int(days[0]["date"][5:7]) - 1
        if m_idx != last_month:
            month_starts.append((wi, MONTH_NAMES[m_idx]))
            last_month = m_idx

    # Drop a tiny leading partial month if the next month starts within 2 columns
    if len(month_starts) >= 2 and month_starts[1][0] - month_starts[0][0] <= 2:
        month_starts.pop(0)

    month_paths = []
    last_label_col = -4
    for wi, m_name in month_starts:
        if wi - last_label_col >= 3:
            mx = grid_x + wi * pitch
            my = grid_y - 16
            md, _ = text_to_path(m_name, mx, my, scale=1.5)
            month_paths.append(f'<path d="{md}" fill="#8D95A3" shape-rendering="crispEdges"/>')
            last_label_col = wi

    # Day labels on the left (MON=1, WED=3, FRI=5) in pixel font
    day_paths = []
    for wd, lbl in ((1, "MON"), (3, "WED"), (5, "FRI")):
        lw = measure_text(lbl, scale=1.5)
        lx = grid_x - 12 - lw
        ly = grid_y + wd * pitch + 1
        ld, _ = text_to_path(lbl, lx, ly, scale=1.5)
        day_paths.append(f'<path d="{ld}" fill="#8D95A3" shape-rendering="crispEdges"/>')

    # Contribution squares
    cell_rects = []
    glow_rects = []
    for wi, week in enumerate(weeks):
        for day in week.get("contributionDays", []):
            wd = int(day["weekday"])
            lvl = day.get("contributionLevel", "NONE")
            color = LEVEL_COLORS.get(lvl, LEVEL_COLORS["NONE"])
            rx = grid_x + wi * pitch
            ry = grid_y + wd * pitch
            cell_rects.append(
                f'<rect x="{rx}" y="{ry}" width="{cell}" height="{cell}" rx="2" fill="{color}"/>'
            )
            if lvl == "FOURTH_QUARTILE":
                glow_rects.append(
                    f'<rect x="{rx}" y="{ry}" width="{cell}" height="{cell}" rx="2" fill="#FFFFFF"/>'
                )

    # Bottom-right legend: LESS [5 squares] MORE
    legend_y = grid_y + 7 * pitch + 10
    legend_right = grid_x + grid_w  # 831
    more_w = measure_text("MORE", scale=1.5)
    less_w = measure_text("LESS", scale=1.5)
    sq_sz = 11
    sq_gap = 4
    squares_w = 5 * sq_sz + 4 * sq_gap
    more_x = legend_right - more_w
    squares_x = more_x - 10 - squares_w
    less_x = squares_x - 10 - less_w

    less_d, _ = text_to_path("LESS", less_x, legend_y + 0.5, scale=1.5)
    more_d, _ = text_to_path("MORE", more_x, legend_y + 0.5, scale=1.5)
    legend_squares = []
    for i, lvl in enumerate(
        ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
    ):
        sx = squares_x + i * (sq_sz + sq_gap)
        legend_squares.append(
            f'<rect x="{sx}" y="{legend_y}" width="{sq_sz}" height="{sq_sz}" rx="2" fill="{LEVEL_COLORS[lvl]}"/>'
        )

    extra_defs = """
    <filter id="cellGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.2"/>
    </filter>"""

    body = (
        f'\n  <g>{"".join(month_paths)}{"".join(day_paths)}</g>'
        f'\n  <g filter="url(#cellGlow)" opacity="0.55">{"".join(glow_rects)}</g>'
        f'\n  <g>{"".join(cell_rects)}</g>'
        f'\n  <g><path d="{less_d}" fill="#8D95A3" shape-rendering="crispEdges"/>'
        f'{"".join(legend_squares)}'
        f'<path d="{more_d}" fill="#8D95A3" shape-rendering="crispEdges"/></g>'
    )

    keepout = [
        (int(right_x - 12), 14, W - 16, 50),  # keep stars clear of total text
        (36, 74, W - 28, H - 10),             # keep stars clear of graph & legend
    ]

    return render_panel_svg(
        width=W,
        height=H,
        title="CONTRIBUTIONS",
        header_icon_svg=icon_svg,
        header_right_svg=header_right_svg,
        body_svg=body,
        extra_defs=extra_defs,
        star_seed=197503,
        star_count=54,
        star_keepout=keepout,
        twinkle_max=7,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build dynamic GitHub profile panels.")
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Use built-in offline sample data instead of calling the GitHub GraphQL API.",
    )
    parser.add_argument("--username", default=USERNAME, help="GitHub username (default: sarkar-akash).")
    args = parser.parse_args()

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    if args.sample:
        data = build_sample_data()
        print("Using built-in SAMPLE data.")
    else:
        token = os.environ.get("GH_TOKEN", "").strip()
        if not token:
            raise SystemExit("Error: GH_TOKEN environment variable is required (or pass --sample).")
        data = fetch_github_data(args.username, token)
        print(f"Fetched live GitHub data for {args.username}: {data['total_contributions']} contributions.")

    stats_svg = render_stats_panel(data)
    contrib_svg = render_contributions_panel(data)

    stats_path = ASSETS_DIR / "panel-stats.svg"
    contrib_path = ASSETS_DIR / "panel-contributions.svg"
    stats_path.write_text(stats_svg, encoding="utf-8")
    contrib_path.write_text(contrib_svg, encoding="utf-8")

    print(f"panel-stats.svg: {len(stats_svg.encode('utf-8'))} bytes")
    print(f"panel-contributions.svg: {len(contrib_svg.encode('utf-8'))} bytes")


if __name__ == "__main__":
    main()
