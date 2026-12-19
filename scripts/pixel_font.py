"""Shared pixel font & SVG void-panel primitives for sarkar-akash/sarkar-akash.

Every glyph is a 5x7 bitmap (narrower for I, 1, !, ', ., ,, :; taller for $)
reconstructed pixel-for-pixel from the user's reference font image.
No <text> or @font-face is ever emitted: all text becomes merged <path> data.
"""

from __future__ import annotations

import math
import random

# Exact 5x7 pixel grid glyphs (uppercase only).
# '$' is 9 rows tall in the reference image (1 row ascender, 1 row descender);
# here rows 0..6 align with the cap-height baseline, so '$' keeps a crisp 7-row
# height that matches all numbers cleanly when rendered inline.
GLYPHS: dict[str, list[str]] = {
    "A": [
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        "#####",
        "#...#",
        "#...#",
    ],
    "B": [
        "####.",
        "#...#",
        "#...#",
        "####.",
        "#...#",
        "#...#",
        "####.",
    ],
    "C": [
        ".###.",
        "#...#",
        "#....",
        "#....",
        "#....",
        "#...#",
        ".###.",
    ],
    "D": [
        "###..",
        "#..#.",
        "#...#",
        "#...#",
        "#...#",
        "#..#.",
        "###..",
    ],
    "E": [
        "#####",
        "#....",
        "#....",
        "####.",
        "#....",
        "#....",
        "#####",
    ],
    "F": [
        "#####",
        "#....",
        "#....",
        "####.",
        "#....",
        "#....",
        "#....",
    ],
    "G": [
        ".###.",
        "#...#",
        "#....",
        "#....",
        "#..##",
        "#...#",
        ".###.",
    ],
    "H": [
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#####",
        "#...#",
        "#...#",
    ],
    "I": [
        "###",
        ".#.",
        ".#.",
        ".#.",
        ".#.",
        ".#.",
        "###",
    ],
    "J": [
        "..###",
        "....#",
        "....#",
        "....#",
        "....#",
        "#...#",
        ".###.",
    ],
    "K": [
        "#...#",
        "#..#.",
        "#.#..",
        "##...",
        "#.#..",
        "#..#.",
        "#...#",
    ],
    "L": [
        "#....",
        "#....",
        "#....",
        "#....",
        "#....",
        "#....",
        "#####",
    ],
    "M": [
        "#...#",
        "##.##",
        "#.#.#",
        "#.#.#",
        "#...#",
        "#...#",
        "#...#",
    ],
    "N": [
        "#...#",
        "#...#",
        "#...#",
        "##..#",
        "#.#.#",
        "#..##",
        "#...#",
    ],
    "O": [
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ],
    "P": [
        "####.",
        "#...#",
        "#...#",
        "####.",
        "#....",
        "#....",
        "#....",
    ],
    "Q": [
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        "#.#.#",
        "#..#.",
        ".##.#",
    ],
    "R": [
        "####.",
        "#...#",
        "#...#",
        "####.",
        "#...#",
        "#...#",
        "#...#",
    ],
    "S": [
        ".###.",
        "#...#",
        "#....",
        ".###.",
        "....#",
        "#...#",
        ".###.",
    ],
    "T": [
        "#####",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
    ],
    "U": [
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ],
    "V": [
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".#.#.",
        ".#.#.",
        "..#..",
    ],
    "W": [
        "#...#",
        "#...#",
        "#.#.#",
        "#.#.#",
        "#.#.#",
        ".#.#.",
        ".#.#.",
    ],
    "X": [
        "#...#",
        "#...#",
        ".#.#.",
        "..#..",
        ".#.#.",
        "#...#",
        "#...#",
    ],
    "Y": [
        "#...#",
        "#...#",
        ".#.#.",
        ".#.#.",
        "..#..",
        "..#..",
        "..#..",
    ],
    "Z": [
        "#####",
        "....#",
        "...#.",
        "..#..",
        ".#...",
        "#....",
        "#####",
    ],
    "0": [
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ],
    "1": [
        ".#.",
        "##.",
        ".#.",
        ".#.",
        ".#.",
        ".#.",
        "###",
    ],
    "2": [
        ".###.",
        "#...#",
        "....#",
        "...#.",
        "..#..",
        ".#...",
        "#####",
    ],
    "3": [
        ".###.",
        "#...#",
        "....#",
        "..##.",
        "....#",
        "#...#",
        ".###.",
    ],
    "4": [
        "...#.",
        "..##.",
        ".#.#.",
        "#..#.",
        "#..#.",
        "#####",
        "...#.",
    ],
    "5": [
        "#####",
        "#....",
        "#....",
        "####.",
        "....#",
        "#...#",
        ".###.",
    ],
    "6": [
        ".###.",
        "#...#",
        "#....",
        "####.",
        "#...#",
        "#...#",
        ".###.",
    ],
    "7": [
        "#####",
        "....#",
        "....#",
        "...#.",
        "..#..",
        ".#...",
        "#....",
    ],
    "8": [
        ".###.",
        "#...#",
        "#...#",
        ".###.",
        "#...#",
        "#...#",
        ".###.",
    ],
    "9": [
        ".###.",
        "#...#",
        "#...#",
        ".####",
        "....#",
        "#...#",
        ".###.",
    ],
    "'": [
        ".#",
        ".#",
        "#.",
        "..",
        "..",
        "..",
        "..",
    ],
    "!": [
        "#",
        "#",
        "#",
        "#",
        "#",
        ".",
        "#",
    ],
    "?": [
        ".###.",
        "#...#",
        "....#",
        "...#.",
        "..#..",
        ".....",
        "..#..",
    ],
    "$": [
        ".###.",
        "#.#.#",
        "#.#..",
        ".###.",
        "..#.#",
        "#.#.#",
        ".###.",
    ],
    "+": [
        ".....",
        "..#..",
        "..#..",
        "#####",
        "..#..",
        "..#..",
        ".....",
    ],
    "-": [
        ".....",
        ".....",
        ".....",
        "#####",
        ".....",
        ".....",
        ".....",
    ],
    "/": [
        "....#",
        "...#.",
        "...#.",
        "..#..",
        ".#...",
        ".#...",
        "#....",
    ],
    ".": [
        ".",
        ".",
        ".",
        ".",
        ".",
        ".",
        "#",
    ],
    ",": [
        "..",
        "..",
        "..",
        "..",
        ".#",
        ".#",
        "#.",
    ],
    ":": [
        ".",
        ".",
        "#",
        ".",
        ".",
        "#",
        ".",
    ],
    "#": [
        ".#.#.",
        ".#.#.",
        "#####",
        ".#.#.",
        "#####",
        ".#.#.",
        ".#.#.",
    ],
}

LETTER_GAP = 1
SPACE_WIDTH = 4


def _validate(text: str) -> None:
    for ch in text:
        if ch == " ":
            continue
        if ch not in GLYPHS:
            raise ValueError(
                f"Unsupported character {ch!r} in {text!r}. "
                "pixel_font supports uppercase A-Z, 0-9, space, and ' ! ? $ + - / . , : #"
            )


def measure_text(text: str, scale: float = 1.0, letter_gap: int = LETTER_GAP) -> float:
    """Return rendered pixel width of uppercase text at the given scale."""
    _validate(text)
    units = 0
    for i, ch in enumerate(text):
        if ch == " ":
            units += SPACE_WIDTH
        else:
            units += len(GLYPHS[ch][0])
            if i + 1 < len(text) and text[i + 1] != " ":
                units += letter_gap
    return units * scale


def text_to_path(
    text: str,
    x0: float,
    y0: float,
    scale: float,
    letter_gap: int = LETTER_GAP,
) -> tuple[str, float]:
    """Convert uppercase pixel text to merged horizontal-run SVG <path> data."""
    _validate(text)
    cmds: list[str] = []
    cursor = 0
    for i, ch in enumerate(text):
        if ch == " ":
            cursor += SPACE_WIDTH
            continue
        rows = GLYPHS[ch]
        gw = len(rows[0])
        for ry, row in enumerate(rows):
            rx = 0
            while rx < gw:
                if row[rx] == "#":
                    start = rx
                    while rx < gw and row[rx] == "#":
                        rx += 1
                    run = rx - start
                    px = x0 + (cursor + start) * scale
                    py = y0 + ry * scale
                    pw = run * scale
                    cmds.append(f"M{px:g} {py:g}h{pw:g}v{scale:g}h-{pw:g}Z")
                else:
                    rx += 1
        cursor += gw
        if i + 1 < len(text) and text[i + 1] != " ":
            cursor += letter_gap
    return "".join(cmds), cursor * scale


def generate_panel_stars(
    width: int,
    height: int,
    *,
    seed: int,
    count: int = 56,
    header_h: int = 64,
    keepout_rects: list[tuple[int, int, int, int]] | None = None,
    twinkle_max: int = 8,
) -> tuple[str, bool]:
    """Generate subtle pixelated stars (2x2, 3x3, occasional 4x4) for panels.

    Stars live mostly in the header strip and margins, at 15-45% opacity, with
    at most `twinkle_max` stars slowly twinkling (6-9s). No shooting stars,
    no plus/cross/sparkle shapes.
    """
    rng = random.Random(seed)
    keepout = keepout_rects or []
    stars: list[tuple[int, int, int, float, str | None, float]] = []

    def in_keepout(x: int, y: int, s: int) -> bool:
        for kx0, ky0, kx1, ky1 in keepout:
            if not (x + s < kx0 or x > kx1 or y + s < ky0 or y > ky1):
                return True
        return False

    def too_close(x: int, y: int, s: int) -> bool:
        cx, cy = x + s / 2, y + s / 2
        for sx, sy, ss, *_ in stars:
            if math.hypot(cx - (sx + ss / 2), cy - (sy + ss / 2)) < max(s, ss) + 10:
                return True
        return False

    attempts = 0
    while len(stars) < count and attempts < 6000:
        attempts += 1
        size = 2 if rng.random() < 0.72 else (3 if rng.random() < 0.85 else 4)
        # Bias ~60% into the header strip, ~40% into outer margins
        zone = rng.random()
        if zone < 0.58:
            x = rng.randint(18, width - 18 - size)
            y = rng.randint(8, max(12, header_h - 8 - size))
        elif zone < 0.79:
            x = rng.randint(10, 26 - size)
            y = rng.randint(header_h, max(header_h + 1, height - 10 - size))
        else:
            x = rng.randint(width - 26, width - 10 - size)
            y = rng.randint(header_h, max(header_h + 1, height - 10 - size))

        # Keep clear of rounded corners
        if (
            (x < 22 and y < 22)
            or (x + size > width - 22 and y < 22)
            or (x < 22 and y + size > height - 22)
            or (x + size > width - 22 and y + size > height - 22)
        ):
            continue
        if in_keepout(x, y, size):
            continue
        if too_close(x, y, size):
            continue

        opacity = round(rng.uniform(0.15, 0.45), 2)
        stars.append((x, y, size, opacity, None, 0.0))

    # Pick up to twinkle_max stars to twinkle slowly (6-9s)
    twinkle_n = min(twinkle_max, len(stars))
    twinkle_idxs = set(rng.sample(range(len(stars)), twinkle_n))
    speeds = ["tw1", "tw2", "tw3"]

    rects: list[str] = []
    for i, (x, y, s, op, _, _) in enumerate(stars):
        if i in twinkle_idxs:
            cls = speeds[i % len(speeds)]
            dur_max = 6.2 if cls == "tw1" else (7.6 if cls == "tw2" else 8.8)
            delay = -round(rng.uniform(0, dur_max), 2)
            rects.append(
                f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="#FFFFFF" '
                f'class="{cls}" style="animation-delay:{delay}s"/>'
            )
        else:
            rects.append(
                f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="#FFFFFF" opacity="{op}"/>'
            )

    return "".join(rects), twinkle_n > 0


def render_panel_svg(
    *,
    width: int,
    height: int,
    title: str,
    header_icon_svg: str,
    header_right_svg: str = "",
    body_svg: str = "",
    extra_defs: str = "",
    star_seed: int = 42,
    star_count: int = 58,
    star_keepout: list[tuple[int, int, int, int]] | None = None,
    twinkle_max: int = 8,
    include_divider: bool = True,
) -> str:
    """Wrap content in the standard 900px void-with-stars panel frame."""
    header_h = 64
    title_scale = 3
    title_x = 76
    title_y = 22
    title_d, title_w = text_to_path(title, title_x, title_y, title_scale)

    # Always keep stars out of header icon box and header title
    keepout = [
        (16, 6, 66, 58),  # 40x40 icon box + padding
        (title_x - 10, title_y - 8, int(title_x + title_w + 12), title_y + 21 + 8),
    ]
    if star_keepout:
        keepout.extend(star_keepout)

    stars_svg, has_twinkle = generate_panel_stars(
        width,
        height,
        seed=star_seed,
        count=star_count,
        header_h=header_h,
        keepout_rects=keepout,
        twinkle_max=twinkle_max,
    )

    style_block = ""
    if has_twinkle:
        style_block = """
  <style>
    @keyframes panelTwinkle {
      0%, 100% { opacity: 0.14; }
      50% { opacity: 0.48; }
    }
    .tw1 { animation: panelTwinkle 6.2s ease-in-out infinite; }
    .tw2 { animation: panelTwinkle 7.6s ease-in-out infinite; }
    .tw3 { animation: panelTwinkle 8.8s ease-in-out infinite; }
    @media (prefers-reduced-motion: reduce) {
      .tw1, .tw2, .tw3 { animation: none; opacity: 0.30; }
    }
  </style>"""

    divider_svg = ""
    if include_divider:
        divider_svg = (
            f'\n  <line x1="24" y1="{header_h}" x2="{width - 24}" y2="{header_h}" '
            'stroke="#FFFFFF" stroke-opacity="0.12" stroke-width="1"/>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{title}">
  <title>{title}</title>
  <defs>
    <linearGradient id="panelBg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#05060B"/>
      <stop offset="50%" stop-color="#080A10"/>
      <stop offset="100%" stop-color="#040508"/>
    </linearGradient>
    <clipPath id="panelClip">
      <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="17"/>
    </clipPath>{extra_defs}
  </defs>{style_block}

  <!-- Panel void background -->
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="18" fill="url(#panelBg)" stroke="#262B38" stroke-width="1"/>

  <!-- Faint pixelated stars (mostly header strip & margins) -->
  <g clip-path="url(#panelClip)" shape-rendering="crispEdges">
    {stars_svg}
  </g>

  <!-- Header icon box -->
  <rect x="24" y="12" width="40" height="40" rx="11" fill="#0B0B0F" stroke="#4D5464" stroke-width="1"/>
  <g fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    {header_icon_svg}
  </g>

  <!-- Header title -->
  <path d="{title_d}" fill="#FFFFFF" shape-rendering="crispEdges"/>{header_right_svg}{divider_svg}{body_svg}
</svg>
'''
