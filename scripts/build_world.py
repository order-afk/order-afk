#!/usr/bin/env python3
"""Deterministic, zero-dependency PS1 pixel renderer for order-afk castle maps.

Compiles map/world.json into 840px-wide panoramic Castlevania: SotN / Bloodstained
castle map SVGs (assets/harita-tr.svg and assets/harita-en.svg) using embedded
bitmap pixel fonts with full Turkish diacritic support and merged crispEdges rects.

Uses Python 3 standard library only.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_WORLD_PATH = REPO_ROOT / "map" / "world.json"
DEFAULT_ASSETS_DIR = REPO_ROOT / "assets"

# ---------------------------------------------------------------------------
# Embedded Bitmap Pixel Fonts (with dedicated diacritic headroom & cedilla rows)
# ---------------------------------------------------------------------------

# Primary HUD font: 12 rows total
#   rows 0..1 : upper diacritics (breve, dots)
#   row  2    : guaranteed 1px air gap above cap height
#   rows 3..9 : 7px uppercase body
#   rows 10..11: 2px lower cedilla tail
FONT_5X7_BODY: dict[str, tuple[str, ...]] = {
    " ": ("...", "...", "...", "...", "...", "...", "..."),
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"),
    "J": ("..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#...#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", ".#.#.", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", ".#.#.", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#.", ".##.", "..#.", "..#.", "..#.", "..#.", ".###"),
    "2": (".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("#..#.", "#..#.", "#..#.", "#####", "...#.", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "####.", "#...#", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."),
    "-": ("....", "....", "....", "####", "....", "....", "...."),
    "/": ("...#", "...#", "..#.", "..#.", ".#..", ".#..", "#..."),
    "|": ("#", "#", "#", "#", "#", "#", "#"),
    ".": ("..", "..", "..", "..", "..", "##", "##"),
    ":": ("..", "##", "##", "..", "##", "##", ".."),
    "%": ("##..#", "##.#.", "..#..", "..#..", ".#.##", "#..##", "....."),
    "[": ("###", "#..", "#..", "#..", "#..", "#..", "###"),
    "]": ("###", "..#", "..#", "..#", "..#", "..#", "###"),
    "(": (".##", "#..", "#..", "#..", "#..", "#..", ".##"),
    ")": ("##.", "..#", "..#", "..#", "..#", "..#", "##."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "!": ("#", "#", "#", "#", "#", ".", "#"),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
}

# Tiny nameplate & legend font: 10 rows total
#   rows 0..1 : upper diacritics (breve, dots)
#   row  2    : guaranteed 1px air gap above cap height
#   rows 3..7 : 5px uppercase body
#   rows 8..9 : 2px lower cedilla tail
FONT_4X5_BODY: dict[str, tuple[str, ...]] = {
    " ": ("..", "..", "..", "..", ".."),
    "A": (".##.", "#..#", "####", "#..#", "#..#"),
    "B": ("###.", "#..#", "###.", "#..#", "###."),
    "C": (".###", "#...", "#...", "#...", ".###"),
    "D": ("###.", "#..#", "#..#", "#..#", "###."),
    "E": ("####", "#...", "###.", "#...", "####"),
    "F": ("####", "#...", "###.", "#...", "#..."),
    "G": (".###", "#...", "#.##", "#..#", ".###"),
    "H": ("#..#", "#..#", "####", "#..#", "#..#"),
    "I": ("###", ".#.", ".#.", ".#.", "###"),
    "J": ("..##", "...#", "...#", "#..#", ".##."),
    "K": ("#..#", "#.#.", "##..", "#.#.", "#..#"),
    "L": ("#...", "#...", "#...", "#...", "####"),
    "M": ("#...#", "##.##", "#.#.#", "#...#", "#...#"),
    "N": ("#..#", "##.#", "#.##", "#..#", "#..#"),
    "O": (".##.", "#..#", "#..#", "#..#", ".##."),
    "P": ("###.", "#..#", "###.", "#...", "#..."),
    "Q": (".##.", "#..#", "#..#", "#.##", ".###"),
    "R": ("###.", "#..#", "###.", "#.#.", "#..#"),
    "S": (".###", "#...", ".##.", "...#", "###."),
    "T": ("###", ".#.", ".#.", ".#.", ".#."),
    "U": ("#..#", "#..#", "#..#", "#..#", ".##."),
    "V": ("#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#.#.#", "##.##", "#...#"),
    "X": ("#..#", ".##.", ".##.", "#..#", "#..#"),
    "Y": ("#.#", "#.#", ".#.", ".#.", ".#."),
    "Z": ("####", "..#.", ".#..", "#...", "####"),
    "0": (".##.", "#.##", "##.#", "#..#", ".##."),
    "1": (".#.", "##.", ".#.", ".#.", "###"),
    "2": ("###.", "...#", ".##.", "#...", "####"),
    "3": ("###.", "...#", ".##.", "...#", "###."),
    "4": ("#..#", "#..#", "####", "...#", "...#"),
    "5": ("####", "#...", "###.", "...#", "###."),
    "6": (".###", "#...", "###.", "#..#", ".##."),
    "7": ("####", "...#", "..#.", ".#..", ".#.."),
    "8": (".##.", "#..#", ".##.", "#..#", ".##."),
    "9": (".##.", "#..#", ".###", "...#", "###."),
    "-": ("...", "...", "###", "...", "..."),
    "/": ("..#", "..#", ".#.", "#..", "#.."),
    "|": ("#", "#", "#", "#", "#"),
    ".": (".", ".", ".", ".", "#"),
    ":": (".", "#", ".", "#", "."),
    "%": ("#.#", "..#", ".#.", "#..", "#.#"),
    "[": ("##", "#.", "#.", "#.", "##"),
    "]": ("##", ".#", ".#", ".#", "##"),
    "(": (".#", "#.", "#.", "#.", ".#"),
    ")": ("#.", ".#", ".#", ".#", "#."),
    "+": ("...", ".#.", "###", ".#.", "..."),
    "!": ("#", "#", "#", ".", "#"),
    "_": ("...", "...", "...", "...", "###"),
}


@dataclass(frozen=True)
class PixelFont:
    name: str
    ascent: int       # rows 0..(ascent-1) reserved for upper diacritics + 1px air gap
    body_height: int
    descent: int      # rows reserved for cedillas below body
    letter_spacing: int
    glyphs: dict[str, tuple[str, ...]]

    @property
    def total_height(self) -> int:
        return self.ascent + self.body_height + self.descent

    def glyph(self, ch: str) -> tuple[str, ...]:
        if ch in self.glyphs:
            return self.glyphs[ch]
        up = _tr_upper_char(ch)
        if up in self.glyphs:
            return self.glyphs[up]
        raise KeyError(f"Font '{self.name}' missing glyph for {ch!r} (upper {up!r})")

    def measure_width(self, text: str) -> int:
        if not text:
            return 0
        total = 0
        for idx, ch in enumerate(text):
            g = self.glyph(ch)
            total += len(g[0])
            if idx < len(text) - 1:
                total += self.letter_spacing
        return total

    def ink_bounds_y(self, text: str) -> tuple[int, int]:
        """Return (min_row, max_row) inclusive of inked pixels for `text`."""
        min_r = self.total_height
        max_r = -1
        for ch in text:
            g = self.glyph(ch)
            for r_idx, row in enumerate(g):
                if "#" in row:
                    if r_idx < min_r:
                        min_r = r_idx
                    if r_idx > max_r:
                        max_r = r_idx
        if max_r < min_r:
            return (self.ascent, self.ascent + self.body_height - 1)
        return (min_r, max_r)


def _tr_upper_char(ch: str) -> str:
    if ch == "i":
        return "İ"
    if ch == "ı":
        return "I"
    return ch.upper()


def _build_full_glyphs(
    body_map: dict[str, tuple[str, ...]],
    ascent: int,
    descent: int,
    tiny: bool,
) -> dict[str, tuple[str, ...]]:
    full: dict[str, tuple[str, ...]] = {}

    def pad_glyph(
        body: tuple[str, ...],
        top_rows: tuple[str, ...] | None = None,
        bot_rows: tuple[str, ...] | None = None,
    ) -> tuple[str, ...]:
        w = len(body[0])
        blank = "." * w
        top = top_rows if top_rows is not None else (blank,) * ascent
        bot = bot_rows if bot_rows is not None else (blank,) * descent
        assert len(top) == ascent and len(bot) == descent
        return top + body + bot

    for ch, body in body_map.items():
        full[ch] = pad_glyph(body)

    if not tiny:
        # 5x7 primary font Turkish glyphs (ascent=3: rows 0..1 diacritic, row 2 blank air; descent=2)
        full["Ç"] = pad_glyph(body_map["C"], bot_rows=("..#..", ".##.."))
        full["Ş"] = pad_glyph(body_map["S"], bot_rows=("..#..", ".##.."))
        full["Ğ"] = pad_glyph(body_map["G"], top_rows=("#...#", ".###.", "....."))
        full["İ"] = pad_glyph(body_map["I"], top_rows=("...", ".#.", "..."))
        full["Ö"] = pad_glyph(body_map["O"], top_rows=(".....", ".#.#.", "....."))
        full["Ü"] = pad_glyph(body_map["U"], top_rows=(".....", ".#.#.", "....."))
    else:
        # 4x5 tiny font Turkish glyphs (ascent=3: rows 0..1 diacritic, row 2 blank air; descent=2)
        full["Ç"] = pad_glyph(body_map["C"], bot_rows=("..#.", ".##."))
        full["Ş"] = pad_glyph(body_map["S"], bot_rows=("..#.", ".##."))
        full["Ğ"] = pad_glyph(body_map["G"], top_rows=("#..#", ".##.", "...."))
        full["İ"] = pad_glyph(body_map["I"], top_rows=("...", ".#.", "..."))
        full["Ö"] = pad_glyph(body_map["O"], top_rows=("....", "#..#", "...."))
        full["Ü"] = pad_glyph(body_map["U"], top_rows=("....", "#..#", "...."))

    return full


FONT_PRIMARY = PixelFont(
    name="primary_5x7",
    ascent=3,
    body_height=7,
    descent=2,
    letter_spacing=1,
    glyphs=_build_full_glyphs(FONT_5X7_BODY, ascent=3, descent=2, tiny=False),
)

FONT_TINY = PixelFont(
    name="tiny_4x5",
    ascent=3,
    body_height=5,
    descent=2,
    letter_spacing=1,
    glyphs=_build_full_glyphs(FONT_4X5_BODY, ascent=3, descent=2, tiny=True),
)


# ---------------------------------------------------------------------------
# SVG Primitive & Pixel Run-Length Merging Helpers
# ---------------------------------------------------------------------------


def merge_row_runs(
    pixels: list[tuple[int, int]],
    fill: str,
    opacity: str | None = None,
) -> list[str]:
    """Merge horizontally adjacent 1x1 pixels into compact <rect> elements."""
    by_row: dict[int, list[int]] = {}
    for x, y in pixels:
        by_row.setdefault(y, []).append(x)

    rects: list[str] = []
    for y in sorted(by_row):
        xs = sorted(set(by_row[y]))
        if not xs:
            continue
        run_start = xs[0]
        run_prev = xs[0]
        for x in xs[1:]:
            if x == run_prev + 1:
                run_prev = x
            else:
                rects.append(
                    f'<rect x="{run_start}" y="{y}" width="{run_prev - run_start + 1}" height="1"/>'
                )
                run_start = x
                run_prev = x
        rects.append(
            f'<rect x="{run_start}" y="{y}" width="{run_prev - run_start + 1}" height="1"/>'
        )
    if not rects:
        return []
    op_attr = f' fill-opacity="{opacity}"' if opacity is not None else ""
    return [f'<g fill="{fill}"{op_attr}>' + "".join(rects) + "</g>"]


def rect_el(
    x: int,
    y: int,
    w: int,
    h: int,
    fill: str,
    opacity: str | None = None,
    css_class: str | None = None,
) -> str:
    attrs = [
        f'x="{x}"',
        f'y="{y}"',
        f'width="{w}"',
        f'height="{h}"',
        f'fill="{fill}"',
    ]
    if opacity is not None:
        attrs.append(f'fill-opacity="{opacity}"')
    if css_class is not None:
        attrs.append(f'class="{css_class}"')
    return "<rect " + " ".join(attrs) + "/>"


def render_bitmap_text(
    text: str,
    x: int,
    y: int,
    font: PixelFont,
    fill: str,
    shadow: str | None = None,
) -> list[str]:
    """Render `text` at `(x, y)` where `y` is row 0 of the font glyph box."""
    pixels: list[tuple[int, int]] = []
    cx = x
    for ch in text:
        g = font.glyph(ch)
        gw = len(g[0])
        for ry, row in enumerate(g):
            for rx, cell in enumerate(row):
                if cell == "#":
                    pixels.append((cx + rx, y + ry))
        cx += gw + font.letter_spacing

    out: list[str] = []
    if shadow is not None:
        shadow_pixels = [(px + 1, py + 1) for px, py in pixels]
        out.extend(merge_row_runs(shadow_pixels, shadow))
    out.extend(merge_row_runs(pixels, fill))
    return out


# ---------------------------------------------------------------------------
# Reusable PS1 SotN Window Renderer
# ---------------------------------------------------------------------------


def draw_ps1_window(
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    gradient_bands: tuple[str, ...] = ("#1c3ba3", "#162f85", "#112468", "#0c194a", "#081134"),
    outer_silhouette: str = "#03050a",
    silver_light: str = "#c8d6f0",
    silver_mid: str = "#8ea6d6",
    silver_dark: str = "#526a9e",
    inner_rim: str = "#070b14",
    stud_color: str = "#e6c35c",
    fill_override: str | None = None,
) -> list[str]:
    """Render a classic PS1 SotN beveled window frame with 1px dark outer silhouette."""
    els: list[str] = []
    # 1px dark outer silhouette (crisp separation on GitHub Light #ffffff and Dark #0d1117)
    els.append(rect_el(x, y, w, h, outer_silhouette))

    # 1px metallic cool-silver bevel
    bx, by, bw, bh = x + 1, y + 1, w - 2, h - 2
    els.append(rect_el(bx, by, bw, 1, silver_light))                 # top highlight
    els.append(rect_el(bx, by, 1, bh, silver_mid))                   # left mid-silver
    els.append(rect_el(bx, by + bh - 1, bw, 1, silver_dark))         # bottom shaded bevel
    els.append(rect_el(bx + bw - 1, by, 1, bh, silver_dark))         # right shaded bevel
    # Crisp bright top-left specular pixel
    els.append(rect_el(bx, by, 1, 1, "#e8f0ff"))

    # 1px dark inner rim
    ix, iy, iw, ih = x + 2, y + 2, w - 4, h - 4
    els.append(rect_el(ix, iy, iw, ih, inner_rim))

    # Interior fill (either stepped SotN blue gradient or solid midnight-slate void)
    fx, fy, fw, fh = x + 3, y + 3, w - 6, h - 6
    if fill_override is not None:
        els.append(rect_el(fx, fy, fw, fh, fill_override))
    else:
        n_bands = len(gradient_bands)
        for idx, color in enumerate(gradient_bands):
            by0 = fy + (idx * fh) // n_bands
            by1 = fy + ((idx + 1) * fh) // n_bands
            if by1 > by0:
                els.append(rect_el(fx, by0, fw, by1 - by0, color))
        # Subtle top inner highlight gleam
        if fh >= 4:
            els.append(rect_el(fx, fy, fw, 1, "#2a50cc"))

    # Subtle antique-gold corner studs on the bevel corners
    els.append(rect_el(x + 2, y + 2, 1, 1, stud_color))
    els.append(rect_el(x + w - 3, y + 2, 1, 1, stud_color))
    els.append(rect_el(x + 2, y + h - 3, 1, 1, stud_color))
    els.append(rect_el(x + w - 3, y + h - 3, 1, 1, stud_color))
    return els


# ---------------------------------------------------------------------------
# Map Stats Computation (Derived Directly from map/world.json)
# ---------------------------------------------------------------------------


def compute_exploration_stats(world: dict[str, Any]) -> dict[str, Any]:
    """Compute exploration percentage and room counters dynamically from world.json."""
    total_cells = 0
    explored_cells = 0
    total_chambers = 0
    explored_chambers = 0

    for wing in world["wings"]:
        status = wing["status"]
        is_explored = status in ("hub", "active")
        for ch in wing["chambers"]:
            cells = ch["w"] * ch["h"]
            total_cells += cells
            total_chambers += 1
            if is_explored:
                explored_cells += cells
                explored_chambers += 1
        if wing.get("save_room") is not None:
            total_cells += 1
            if is_explored:
                explored_cells += 1
        for annex in wing.get("annexes", []):
            for ach in annex["chambers"]:
                cells = ach["w"] * ach["h"]
                total_cells += cells
                total_chambers += 1
                if is_explored:
                    explored_cells += cells
                    explored_chambers += 1

    for passage in world["passages"]:
        cells = passage["w"] * passage["h"]
        total_cells += cells
        explored_cells += cells

    pct = (explored_cells / total_cells * 100.0) if total_cells else 0.0
    return {
        "explored_cells": explored_cells,
        "total_cells": total_cells,
        "explored_chambers": explored_chambers,
        "total_chambers": total_chambers,
        "pct": pct,
    }


# ---------------------------------------------------------------------------
# Nameplate & Leader Line Geometry
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class NameplateLayout:
    entity_id: str
    status: str
    x: int
    y: int
    w: int
    h: int
    lines: tuple[str, ...]
    line_ys: tuple[int, ...]     # y coordinate of row 0 of FONT_TINY for each line
    line_xs: tuple[int, ...]     # x coordinate of each line
    leader_segments: tuple[tuple[int, int, int, int], ...]  # (x, y, w, h) rect segments
    anchor_dot: tuple[int, int]  # (x, y) pixel where leader meets target room


def _layout_nameplate(
    entity_id: str,
    status: str,
    lbl: dict[str, Any],
    target_rects_px: list[tuple[int, int, int, int]],
) -> NameplateLayout:
    lines = tuple(lbl["lines"])
    font = FONT_TINY

    # Compute tight pixel-exact width & height honoring diacritic headroom and cedillas
    widths = [font.measure_width(line) for line in lines]
    max_w = max(widths)
    # 1px border + 2px inner pad on left and right = 6px total horizontal chrome
    w = max_w + 6

    # Vertical line stacking with guaranteed headroom & zero clipping
    # Inner top starts at dy = 2 (1px border + 1px minimum inner air)
    line_offsets: list[int] = []
    cur_top = 2
    prev_body_bot = -999
    prev_ink_bot = -999

    for idx, line in enumerate(lines):
        min_r, max_r = font.ink_bounds_y(line)
        if idx == 0:
            # Ensure at least 1px air above top-most diacritic AND 2px air above cap body
            y0_from_ink = 2 - min_r
            y0_from_body = 3 - font.ascent
            y0 = max(y0_from_ink, y0_from_body)
        else:
            # Ensure at least 2px air between previous ink bottom (e.g. cedilla) and current ink top (e.g. Ü/İ/Ğ),
            # AND at least 2px clear between cap bodies (total body-to-body gap >= 2px, typically 3px)
            y0_from_ink = (prev_ink_bot + 2) - min_r
            y0_from_body = (prev_body_bot + 3) - font.ascent
            y0 = max(y0_from_ink, y0_from_body)
        line_offsets.append(y0)
        prev_body_bot = y0 + font.ascent + font.body_height - 1
        prev_ink_bot = y0 + max_r

    # Bottom padding: at least 1px air below bottom-most ink (cedilla) AND 2px air below last body + 1px border
    min_h_from_ink = prev_ink_bot + 3
    min_h_from_body = prev_body_bot + 4
    h = max(min_h_from_ink, min_h_from_body)

    # Anchor using world.json box center/left to keep positions faithful and overlap-free
    box_ref = lbl["box"]
    align = lbl.get("align", "middle")
    if align == "start":
        x = box_ref["x"]
    elif align == "end":
        x = box_ref["x"] + box_ref["w"] - w
    else:
        cx = box_ref["x"] + box_ref["w"] // 2
        x = cx - w // 2
    y = box_ref["y"]

    line_xs: list[int] = []
    line_ys: list[int] = []
    for line, lw, dy in zip(lines, widths, line_offsets):
        if align == "start":
            lx = x + 3
        elif align == "end":
            lx = x + w - 3 - lw
        else:
            lx = x + (w - lw) // 2
        line_xs.append(lx)
        line_ys.append(y + dy)

    # Compute orthogonal leader line from nameplate outer edge to target room wall
    target = lbl["target"]
    tx, ty = int(target["x"]), int(target["y"])
    segments, dot = _compute_orthogonal_leader(x, y, w, h, tx, ty, target_rects_px)

    return NameplateLayout(
        entity_id=entity_id,
        status=status,
        x=x,
        y=y,
        w=w,
        h=h,
        lines=lines,
        line_ys=tuple(line_ys),
        line_xs=tuple(line_xs),
        leader_segments=segments,
        anchor_dot=dot,
    )


def _compute_orthogonal_leader(
    nx: int,
    ny: int,
    nw: int,
    nh: int,
    tx: int,
    ty: int,
    target_rects_px: list[tuple[int, int, int, int]],
) -> tuple[tuple[tuple[int, int, int, int], ...], tuple[int, int]]:
    """Create a 1px crisp orthogonal leader line strictly between nameplate edge and target room edge.

    The leader touches the outside of the nameplate border and stops cleanly on the
    target room's outer wall coordinate `(tx, ty)`.
    """
    # Snap target point to the closest point on any target chamber perimeter if needed
    # (world.json targets are already on exact chamber wall coordinates).
    # Determine whether horizontal or vertical straight connection is cleanest:
    # Case 1: target lies vertically above or below the nameplate's horizontal span
    if nx + 2 <= tx <= nx + nw - 3:
        if ty <= ny:
            # Target room is above nameplate -> vertical line from y=ty to y=ny-1
            seg_h = ny - ty
            if seg_h > 0:
                return (((tx, ty, 1, seg_h),), (tx, ty))
        elif ty >= ny + nh:
            # Target room is below nameplate -> vertical line from y=ny+nh to y=ty
            seg_h = ty - (ny + nh) + 1
            if seg_h > 0:
                return (((tx, ny + nh, 1, seg_h),), (tx, ty))

    # Case 2: target lies horizontally left or right of the nameplate's vertical span
    if ny + 2 <= ty <= ny + nh - 3:
        if tx <= nx:
            # Target room is left of nameplate -> horizontal line from x=tx to x=nx-1
            seg_w = nx - tx
            if seg_w > 0:
                return (((tx, ty, seg_w, 1),), (tx, ty))
        elif tx >= nx + nw:
            # Target room is right of nameplate -> horizontal line from x=nx+nw to x=tx
            seg_w = tx - (nx + nw) + 1
            if seg_w > 0:
                return (((nx + nw, ty, seg_w, 1),), (tx, ty))

    # Fallback: 2-segment orthogonal L-bend (horizontal from nameplate mid-y, then vertical to target)
    mid_y = ny + nh // 2
    if tx < nx:
        sx = nx - 1
        h_seg = (tx, mid_y, sx - tx + 1, 1)
    else:
        sx = nx + nw
        h_seg = (sx, mid_y, tx - sx + 1, 1)
    if ty < mid_y:
        v_seg = (tx, ty, 1, mid_y - ty + 1)
    else:
        v_seg = (tx, mid_y, 1, ty - mid_y + 1)
    return ((h_seg, v_seg), (tx, ty))


# ---------------------------------------------------------------------------
# Panoramic Castle Map SVG Renderer
# ---------------------------------------------------------------------------


def _chamber_px_rect(
    ch: dict[str, int],
    off_x: int,
    off_y: int,
    cell: int,
) -> tuple[int, int, int, int]:
    return (
        off_x + ch["x"] * cell,
        off_y + ch["y"] * cell,
        ch["w"] * cell,
        ch["h"] * cell,
    )


def _render_dashed_border(
    x: int,
    y: int,
    w: int,
    h: int,
    color: str,
    dash: int = 2,
    gap: int = 2,
) -> list[str]:
    """Render a crisp 1px pixel-dashed outline strictly inside (x, y, w, h)."""
    pixels: list[tuple[int, int]] = []
    period = dash + gap
    # Top & bottom edges
    for i in range(w):
        if (i % period) < dash or i == 0 or i == w - 1:
            pixels.append((x + i, y))
            pixels.append((x + i, y + h - 1))
    # Left & right edges
    for j in range(1, h - 1):
        if (j % period) < dash:
            pixels.append((x, y + j))
            pixels.append((x + w - 1, y + j))
    return merge_row_runs(pixels, color)


def _render_solid_border(x: int, y: int, w: int, h: int, color: str) -> list[str]:
    return [
        rect_el(x, y, w, 1, color),
        rect_el(x, y + h - 1, w, 1, color),
        rect_el(x, y + 1, 1, h - 2, color),
        rect_el(x + w - 1, y + 1, 1, h - 2, color),
    ]


def _render_diagonal_hatch(
    x: int,
    y: int,
    w: int,
    h: int,
    color: str,
    stride: int = 4,
) -> list[str]:
    """Render crisp 45-degree pixel hatching inside an interior rectangle."""
    pixels: list[tuple[int, int]] = []
    for py in range(y, y + h):
        for px in range(x, x + w):
            if (px + py) % stride == 0:
                pixels.append((px, py))
    return merge_row_runs(pixels, color)


def _render_chamber_interior_grid(
    ch: dict[str, int],
    off_x: int,
    off_y: int,
    cell: int,
    line_color: str,
) -> list[str]:
    """Draw subtle 1px interior cell dividers inside multi-cell rooms for classic SotN grid feel."""
    els: list[str] = []
    rx, ry, rw, rh = _chamber_px_rect(ch, off_x, off_y, cell)
    for cx in range(1, ch["w"]):
        els.append(rect_el(rx + cx * cell, ry + 1, 1, rh - 2, line_color))
    for cy in range(1, ch["h"]):
        els.append(rect_el(rx + 1, ry + cy * cell, rw - 2, 1, line_color))
    return els


def render_castle_map_svg(world: dict[str, Any], lang: str) -> str:
    """Render a complete panoramic PS1 castle map SVG for `lang` ('tr' or 'en')."""
    vp = world["viewport"]
    pal = world["palette"]
    hud_meta = world["meta"]["hud"][lang]

    lw = int(vp["logical_width"])
    lh = int(vp["logical_height"])
    dw = int(vp["display_width"])
    dh = int(vp["display_height"])
    cell = int(vp["cell_size"])
    cols = int(vp["grid_cols"])
    rows = int(vp["grid_rows"])
    off_x = int(vp["grid_offset_x"])
    off_y = int(vp["grid_offset_y"])

    # Layout bands inside 420x244 logical viewport
    hud_y, hud_h = 0, 23
    map_y, map_h = 24, 193      # inner void: x=3..416, y=27..213
    foot_y, foot_h = 218, 26

    # Build quick lookup of cell ownership for doorway interior fills
    cell_fill_map: dict[tuple[int, int], str] = {}
    for wing in world["wings"]:
        status = wing["status"]
        fill = (
            pal["active_fill"]
            if status in ("hub", "active")
            else pal["wip_fill"]
            if status == "wip"
            else pal["sealed_fill"]
        )
        for ch in wing["chambers"]:
            for cy in range(ch["y"], ch["y"] + ch["h"]):
                for cx in range(ch["x"], ch["x"] + ch["w"]):
                    cell_fill_map[(cx, cy)] = fill
        if wing.get("save_room") is not None:
            sr = wing["save_room"]
            cell_fill_map[(sr["x"], sr["y"])] = pal["save_fill"]
        for annex in wing.get("annexes", []):
            for ach in annex["chambers"]:
                for cy in range(ach["y"], ach["y"] + ach["h"]):
                    for cx in range(ach["x"], ach["x"] + ach["w"]):
                        cell_fill_map[(cx, cy)] = pal["annex_fill"]
    for p in world["passages"]:
        for cy in range(p["y"], p["y"] + p["h"]):
            for cx in range(p["x"], p["x"] + p["w"]):
                cell_fill_map[(cx, cy)] = pal["corridor_fill"]

    stats = compute_exploration_stats(world)

    out: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {lw} {lh}" '
        f'width="{dw}" height="{dh}" shape-rendering="crispEdges" role="img" '
        f'aria-label="{world["meta"]["title"][lang]}">',
        f'  <title>{world["meta"]["title"][lang]}</title>',
        "  <style>",
        "    @keyframes afk-blink {",
        "      0%, 49% { opacity: 1; }",
        "      50%, 100% { opacity: 0.22; }",
        "    }",
        "    .afk-cursor { animation: afk-blink 1.1s steps(1, end) infinite; }",
        "  </style>",
    ]

    # 1. TOP PS1 HUD BAR
    out.append(f'  <g id="hud-top" data-bbox="0,{hud_y},{lw},{hud_h}">')
    out.extend("    " + el for el in draw_ps1_window(0, hud_y, lw, hud_h))

    # Left title: ORDER-AFK | ŞATO HARİTASI / CASTLE MAP
    header_text = hud_meta["header"]
    # Primary font y=5 places 7px cap body at y=8..14 (exact vertical center of y=3..19)
    # Diacritics at y=5..6, cedillas at y=15..16 (3px clear of inner borders)
    if " | " in header_text:
        left_part, right_part = header_text.split(" | ", 1)
        hx = 9
        out.extend(
            "    " + el
            for el in render_bitmap_text(
                left_part, hx, 5, FONT_PRIMARY, pal["text_primary"], shadow="#050a1e"
            )
        )
        hx += FONT_PRIMARY.measure_width(left_part) + 4
        out.append("    " + rect_el(hx + 1, 9, 1, 7, "#050a1e"))
        out.append("    " + rect_el(hx, 8, 1, 7, pal["gold_accent"]))
        hx += 5
        out.extend(
            "    " + el
            for el in render_bitmap_text(
                right_part, hx, 5, FONT_PRIMARY, pal["silver_bevel"], shadow="#050a1e"
            )
        )
    else:
        out.extend(
            "    " + el
            for el in render_bitmap_text(
                header_text, 9, 5, FONT_PRIMARY, pal["text_primary"], shadow="#050a1e"
            )
        )

    # Right stats: auto-computed exploration % and room count from world.json
    stat_text = (
        f'{hud_meta["map_stat_prefix"]} {stats["pct"]:.1f}%  '
        f'{stats["explored_chambers"]}/{stats["total_chambers"]} {hud_meta["rooms_suffix"]}'
    )
    stat_w = FONT_PRIMARY.measure_width(stat_text)
    stat_x = lw - 9 - stat_w
    out.extend(
        "    " + el
        for el in render_bitmap_text(
            stat_text, stat_x, 5, FONT_PRIMARY, pal["gold_accent"], shadow="#050a1e"
        )
    )
    out.append("  </g>")

    # 2. MAIN MAP VIEWPORT FRAME & SUBTLE 8px GRID
    out.append(f'  <g id="map-viewport" data-bbox="0,{map_y},{lw},{map_h}">')
    out.extend(
        "    " + el
        for el in draw_ps1_window(0, map_y, lw, map_h, fill_override=pal["void"])
    )
    # Subtle 8px grid inside map inner void (x=3..416, y=27..213)
    grid_lines: list[str] = []
    inner_x0, inner_y0 = 3, map_y + 3
    inner_x1, inner_y1 = lw - 3, map_y + map_h - 3
    grid_color = pal.get("grid_line", "#101a30")
    gx = off_x
    while gx >= inner_x0:
        gx -= cell
    gx += cell
    while gx < inner_x1:
        grid_lines.append(rect_el(gx, inner_y0, 1, inner_y1 - inner_y0, grid_color))
        gx += cell
    gy = off_y
    while gy >= inner_y0:
        gy -= cell
    gy += cell
    while gy < inner_y1:
        grid_lines.append(rect_el(inner_x0, gy, inner_x1 - inner_x0, 1, grid_color))
        gy += cell
    out.append('    <g id="map-grid">')
    out.extend("      " + el for el in grid_lines)
    out.append("    </g>")
    out.append("  </g>")

    # 3. PASSAGES (CORRIDORS & VERTICAL SHAFTS)
    out.append('  <g id="map-passages">')
    for passage in world["passages"]:
        pid = passage["id"]
        rx, ry, rw, rh = _chamber_px_rect(passage, off_x, off_y, cell)
        out.append(f'    <g id="passage-{pid}" data-bbox="{rx},{ry},{rw},{rh}">')
        out.append("      " + rect_el(rx, ry, rw, rh, pal["corridor_fill"]))
        # Subtle interior bevel / depth
        if rw > 2 and rh > 2:
            out.append("      " + rect_el(rx + 1, ry + 1, rw - 2, 1, "#2243b5"))
            out.append("      " + rect_el(rx + 1, ry + rh - 2, rw - 2, 1, "#122670"))
        # Vertical shaft rungs / elevator ticks
        if passage["kind"] == "shaft":
            rung_y = ry + 2
            while rung_y < ry + rh - 1:
                out.append("      " + rect_el(rx + 2, rung_y, rw - 4, 1, "#4e72cc"))
                rung_y += 4
        out.extend("      " + el for el in _render_solid_border(rx, ry, rw, rh, pal["corridor_wall"]))
        out.append("    </g>")
    out.append("  </g>")

    # 4. CASTLE WINGS, ANNEXES, SAVE ROOMS & MARKERS
    out.append('  <g id="map-rooms">')
    for wing in world["wings"]:
        wid = wing["id"]
        status = wing["status"]
        out.append(f'    <g id="wing-{wid}" data-status="{status}">')

        for ch in wing["chambers"]:
            cid = ch["id"]
            rx, ry, rw, rh = _chamber_px_rect(ch, off_x, off_y, cell)
            out.append(f'      <g id="room-{cid}" data-bbox="{rx},{ry},{rw},{rh}">')

            if status in ("hub", "active"):
                out.append("        " + rect_el(rx, ry, rw, rh, pal["active_fill"]))
                # Subtle PS1 top-left highlight & bottom-right shadow inside active room
                out.append("        " + rect_el(rx + 1, ry + 1, rw - 2, 1, "#446df2"))
                out.append("        " + rect_el(rx + 1, ry + rh - 2, rw - 2, 1, "#1f41ba"))
                out.extend(
                    "        " + el
                    for el in _render_chamber_interior_grid(ch, off_x, off_y, cell, "#2549c9")
                )
                out.extend("        " + el for el in _render_solid_border(rx, ry, rw, rh, pal["active_wall"]))
            elif status == "wip":
                out.append("        " + rect_el(rx, ry, rw, rh, pal["wip_fill"]))
                out.extend(
                    "        " + el
                    for el in _render_diagonal_hatch(rx + 1, ry + 1, rw - 2, rh - 2, pal["wip_hatch"], stride=4)
                )
                out.extend(
                    "        " + el
                    for el in _render_chamber_interior_grid(ch, off_x, off_y, cell, "#192d63")
                )
                out.extend("        " + el for el in _render_solid_border(rx, ry, rw, rh, pal["wip_wall"]))
            elif status == "sealed":
                out.append("        " + rect_el(rx, ry, rw, rh, pal["sealed_fill"]))
                out.extend(
                    "        " + el
                    for el in _render_chamber_interior_grid(ch, off_x, off_y, cell, "#121d38")
                )
                out.extend("        " + el for el in _render_dashed_border(rx, ry, rw, rh, pal["sealed_wall"]))

            out.append("      </g>")

        # Save Room (crimson 1x1 cell)
        if wing.get("save_room") is not None:
            sr = wing["save_room"]
            srid = sr["id"]
            sx = off_x + sr["x"] * cell
            sy = off_y + sr["y"] * cell
            out.append(f'      <g id="room-{srid}" data-bbox="{sx},{sy},{cell},{cell}">')
            out.append("        " + rect_el(sx, sy, cell, cell, pal["save_fill"]))
            out.append("        " + rect_el(sx + 1, sy + 1, cell - 2, 1, "#f24952"))
            out.append("        " + rect_el(sx + 1, sy + cell - 2, cell - 2, 1, "#9c161e"))
            out.append("        " + rect_el(sx + 3, sy + 3, 2, 2, "#ffd0d4"))
            out.extend("        " + el for el in _render_solid_border(sx, sy, cell, cell, pal["save_wall"]))
            out.append("      </g>")

        # Annexes (etona-data bright cyan-cobalt)
        for annex in wing.get("annexes", []):
            aid = annex["id"]
            for ach in annex["chambers"]:
                acid = ach["id"]
                ax, ay, aw, ah = _chamber_px_rect(ach, off_x, off_y, cell)
                out.append(f'      <g id="room-{acid}" data-annex="{aid}" data-bbox="{ax},{ay},{aw},{ah}">')
                out.append("        " + rect_el(ax, ay, aw, ah, pal["annex_fill"]))
                out.append("        " + rect_el(ax + 1, ay + 1, aw - 2, 1, "#4a94f5"))
                out.append("        " + rect_el(ax + 1, ay + ah - 2, aw - 2, 1, "#1c5ab8"))
                out.extend(
                    "        " + el
                    for el in _render_chamber_interior_grid(ach, off_x, off_y, cell, "#2167cf")
                )
                out.extend("        " + el for el in _render_solid_border(ax, ay, aw, ah, pal["annex_wall"]))
                out.append("      </g>")

        # Special markers (blinking antique-gold AFK cursor in castle-keep)
        for marker in wing.get("markers", []):
            if marker.get("type") == "afk_cursor":
                mx = off_x + marker["x"] * cell
                my = off_y + marker["y"] * cell
                out.append('      <g id="marker-afk-cursor" class="afk-cursor">')
                # Crisp pixel diamond/beacon cursor inside the cell
                out.append("        " + rect_el(mx + 2, my + 1, 4, 6, "#070b14"))
                out.append("        " + rect_el(mx + 1, my + 2, 6, 4, "#070b14"))
                out.append("        " + rect_el(mx + 3, my + 2, 2, 4, pal["gold_accent"]))
                out.append("        " + rect_el(mx + 2, my + 3, 4, 2, pal["gold_accent"]))
                out.append("        " + rect_el(mx + 3, my + 3, 1, 1, "#fff4c2"))
                out.append("      </g>")

        out.append("    </g>")
    out.append("  </g>")

    # 5. ORTHOGONAL DOORWAYS (OPEN, LOCKED AMBER/GOLD, SEALED/BREAKABLE)
    out.append('  <g id="map-doorways">')
    for door in world["doorways"]:
        did = door["id"]
        x1, y1 = door["from"]
        x2, y2 = door["to"]
        dtype = door["type"]
        fill1 = cell_fill_map[(x1, y1)]
        fill2 = cell_fill_map[(x2, y2)]

        if y1 == y2:
            # Horizontal transition across vertical wall between min_x and max_x
            lx = min(x1, x2)
            wx = off_x + (lx + 1) * cell
            wy = off_y + y1 * cell
            if dtype == "open":
                out.append("    " + rect_el(wx - 1, wy + 2, 1, cell - 4, fill1 if x1 < x2 else fill2))
                out.append("    " + rect_el(wx, wy + 2, 1, cell - 4, fill2 if x1 < x2 else fill1))
            elif dtype == "locked":
                out.append(f'    <g id="door-{did}" data-type="locked">')
                out.append("      " + rect_el(wx - 1, wy + 1, 2, cell - 2, "#070b14"))
                out.append("      " + rect_el(wx - 1, wy + 2, 2, cell - 4, pal["locked_door"]))
                out.append("      " + rect_el(wx - 1, wy + 2, 1, 1, "#fff0b3"))
                out.append("    </g>")
            elif dtype == "sealed":
                out.append(f'    <g id="door-{did}" data-type="sealed">')
                out.append("      " + rect_el(wx - 1, wy + 2, 2, cell - 4, pal["sealed_door"]))
                out.append("      " + rect_el(wx - 1, wy + 3, 1, 1, pal["silver_bevel"]))
                out.append("      " + rect_el(wx, wy + 4, 1, 1, pal["void"]))
                out.append("    </g>")
        else:
            # Vertical transition across horizontal wall between min_y and max_y
            ty = min(y1, y2)
            wx = off_x + x1 * cell
            wy = off_y + (ty + 1) * cell
            if dtype == "open":
                out.append("    " + rect_el(wx + 2, wy - 1, cell - 4, 1, fill1 if y1 < y2 else fill2))
                out.append("    " + rect_el(wx + 2, wy, cell - 4, 1, fill2 if y1 < y2 else fill1))
            elif dtype == "locked":
                out.append(f'    <g id="door-{did}" data-type="locked">')
                out.append("      " + rect_el(wx + 1, wy - 1, cell - 2, 2, "#070b14"))
                out.append("      " + rect_el(wx + 2, wy - 1, cell - 4, 2, pal["locked_door"]))
                out.append("      " + rect_el(wx + 2, wy - 1, 1, 1, "#fff0b3"))
                out.append("    </g>")
            elif dtype == "sealed":
                out.append(f'    <g id="door-{did}" data-type="sealed">')
                out.append("      " + rect_el(wx + 2, wy - 1, cell - 4, 2, pal["sealed_door"]))
                out.append("      " + rect_el(wx + 3, wy - 1, 1, 1, pal["silver_bevel"]))
                out.append("      " + rect_el(wx + 4, wy, 1, 1, pal["void"]))
                out.append("    </g>")
    out.append("  </g>")

    # 6. ORTHOGONAL LEADER LINES & CRISP FRAMED NAMEPLATES
    layouts: list[NameplateLayout] = []
    for wing in world["wings"]:
        t_rects = [_chamber_px_rect(ch, off_x, off_y, cell) for ch in wing["chambers"]]
        layouts.append(
            _layout_nameplate(wing["id"], wing["status"], wing["labels"][lang], t_rects)
        )
        for annex in wing.get("annexes", []):
            a_rects = [_chamber_px_rect(ch, off_x, off_y, cell) for ch in annex["chambers"]]
            layouts.append(
                _layout_nameplate(annex["id"], "annex", annex["labels"][lang], a_rects)
            )

    out.append('  <g id="map-leaders">')
    for np in layouts:
        if np.status in ("hub", "active"):
            lcol = "#6c88c4"
            dcol = pal["gold_accent"]
        elif np.status == "annex":
            lcol = pal["annex_fill"]
            dcol = pal["active_wall"]
        elif np.status == "wip":
            lcol = pal["locked_door"]
            dcol = pal["locked_door"]
        else:
            lcol = pal["sealed_wall"]
            dcol = pal["sealed_door"]

        ax, ay = np.anchor_dot
        out.append(f'    <g id="leader-{np.entity_id}" data-target="{ax},{ay}">')
        for sx, sy, sw, sh in np.leader_segments:
            out.append("      " + rect_el(sx, sy, sw, sh, lcol))
        # Crisp 1x1 anchor highlight pixel right on the room wall contact point
        out.append("      " + rect_el(ax, ay, 1, 1, dcol))
        out.append("    </g>")
    out.append("  </g>")

    out.append('  <g id="map-nameplates">')
    for np in layouts:
        if np.status in ("hub", "active"):
            border_col = "#6c88c4"
            top_hi = "#9ab4e8"
            bg_col = "#091126"
            line_colors = (pal["text_primary"], pal["gold_accent"])
        elif np.status == "annex":
            border_col = pal["annex_fill"]
            top_hi = "#7db5ff"
            bg_col = "#09142b"
            line_colors = ("#8cc4ff",)
        elif np.status == "wip":
            border_col = pal["locked_door"]
            top_hi = "#f5d782"
            bg_col = "#0d152b"
            line_colors = (pal["text_primary"], "#8fb0e8", pal["locked_door"])
        else:
            border_col = pal["sealed_wall"]
            top_hi = "#5c74a8"
            bg_col = "#080d1a"
            line_colors = (pal["text_sealed"], "#6e86b5")

        out.append(
            f'    <g id="nameplate-{np.entity_id}" data-status="{np.status}" '
            f'data-bbox="{np.x},{np.y},{np.w},{np.h}">'
        )
        # Nameplate dark interior + crisp 1px border + top inner specular highlight
        out.append("      " + rect_el(np.x, np.y, np.w, np.h, bg_col))
        out.extend("      " + el for el in _render_solid_border(np.x, np.y, np.w, np.h, border_col))
        out.append("      " + rect_el(np.x + 1, np.y, np.w - 2, 1, top_hi))

        for idx, (line, lx, ly) in enumerate(zip(np.lines, np.line_xs, np.line_ys)):
            col = line_colors[min(idx, len(line_colors) - 1)]
            out.extend("      " + el for el in render_bitmap_text(line, lx, ly, FONT_TINY, col))

        out.append("    </g>")
    out.append("  </g>")

    # 7. BOTTOM PS1 LEGEND BAR
    out.append(f'  <g id="hud-bottom" data-bbox="0,{foot_y},{lw},{foot_h}">')
    out.extend("    " + el for el in draw_ps1_window(0, foot_y, lw, foot_h))

    legend = hud_meta["legend"]
    # Interior of bottom bar: y = 221..240 (height 20px), center y = 230.5
    # FONT_TINY cap body (5px) sits at y = 228..232 when text_y = 225 (diacritics 225..226, cedillas 233..234)
    text_y = foot_y + 7
    swatch_y = foot_y + 10
    cur_x = 9

    def add_swatch(kind: str, label: str) -> None:
        nonlocal cur_x
        if kind == "active":
            out.append("    " + rect_el(cur_x, swatch_y, 6, 5, pal["active_fill"]))
            out.extend("    " + el for el in _render_solid_border(cur_x, swatch_y, 6, 5, pal["active_wall"]))
        elif kind == "wip":
            out.append("    " + rect_el(cur_x, swatch_y, 6, 5, pal["wip_fill"]))
            out.append("    " + rect_el(cur_x + 2, swatch_y + 1, 1, 1, pal["wip_hatch"]))
            out.append("    " + rect_el(cur_x + 3, swatch_y + 2, 1, 1, pal["wip_hatch"]))
            out.extend("    " + el for el in _render_solid_border(cur_x, swatch_y, 6, 5, pal["wip_wall"]))
            out.append("    " + rect_el(cur_x + 5, swatch_y + 1, 1, 3, pal["locked_door"]))
        elif kind == "sealed":
            out.append("    " + rect_el(cur_x, swatch_y, 6, 5, pal["sealed_fill"]))
            out.extend("    " + el for el in _render_dashed_border(cur_x, swatch_y, 6, 5, "#7c96cc", dash=2, gap=1))
        elif kind == "save":
            out.append("    " + rect_el(cur_x, swatch_y, 6, 5, pal["save_fill"]))
            out.extend("    " + el for el in _render_solid_border(cur_x, swatch_y, 6, 5, pal["save_wall"]))
        elif kind == "afk":
            out.append("    " + rect_el(cur_x + 1, swatch_y, 4, 5, "#070b14"))
            out.append("    " + rect_el(cur_x + 2, swatch_y + 1, 2, 3, pal["gold_accent"]))
            out.append("    " + rect_el(cur_x + 1, swatch_y + 2, 4, 1, pal["gold_accent"]))
        cur_x += 8
        out.extend(
            "    " + el
            for el in render_bitmap_text(label, cur_x, text_y, FONT_TINY, pal["text_primary"], shadow="#050a1e")
        )
        cur_x += FONT_TINY.measure_width(label) + 9

    for key in ("active", "wip", "sealed", "save", "afk"):
        add_swatch(key, legend[key])

    # Right-aligned footer tagline: YEREL // AÇIK KAYNAK | LOCAL-FIRST // OPEN SOURCE
    footer_right = hud_meta["footer_right"]
    fr_w = FONT_TINY.measure_width(footer_right)
    fr_x = lw - 9 - fr_w
    out.extend(
        "    " + el
        for el in render_bitmap_text(
            footer_right, fr_x, text_y, FONT_TINY, pal["gold_accent"], shadow="#050a1e"
        )
    )
    out.append("  </g>")
    out.append("</svg>\n")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Custom 8x8 Pixel Icons for Section Headings (Step 3)
# ---------------------------------------------------------------------------

ICON_PALETTE: dict[str, str] = {
    ".": "",
    "G": "#e6c35c",  # antique gold
    "g": "#b89030",  # shaded gold
    "S": "#e8f0ff",  # bright silver-white
    "s": "#9ab4e8",  # muted silver-blue
    "B": "#2e56e6",  # SotN cobalt
    "C": "#4a94f5",  # bright cyan highlight
    "R": "#d92630",  # crimson book spine
    "D": "#070b14",  # dark outline / void
    "W": "#6c88c4",  # steel blue (WIP)
    "A": "#e6b84c",  # amber highlight
}

ICONS_8X8: dict[str, tuple[str, ...]] = {
    # Bookshelf (Farabi / Long Library)
    "bookshelf": (
        "GGGGGGGG",
        "GRBGSCgG",
        "GRBGSCgG",
        "GGGGGGGG",
        "GCBRSGRG",
        "GCBRSGRG",
        "GGGGGGGG",
        "gDDDDDDg",
    ),
    # Chapel bell & sound wave (Prosona / Royal Chapel)
    "chapel": (
        "...GG..S",
        "..GGGG..",
        "..GgGG.S",
        ".GGgGGG.",
        ".GGgGGG.",
        "GGGGGGGG",
        "gggggggg",
        "...SS...",
    ),
    # Retro CRT TV (Etona / Colosseum)
    "crt": (
        ".S....S.",
        "..S..S..",
        "SSSSSSSS",
        "SCCCCCCs",
        "SCSSSSCs",
        "SCCCCCCs",
        "SSSSSSSS",
        ".s....s.",
    ),
    # Clockwork gear (Wrenvox / Clock Tower)
    "gear": (
        "..AA.A..",
        ".AWWWWA.",
        "AWWDDWWA",
        "WWDAADWW",
        "WWDAADWW",
        "AWWDDWWA",
        ".AWWWWA.",
        "..A..A..",
    ),
    # Bat-signal / cave radar (bt-gps-deck / Underground Caverns)
    "bat": (
        "...CC...",
        "..C..C..",
        ".S.SS.S.",
        "SSSDDSSS",
        "SSSSSSSS",
        "SS.SS.SS",
        "S..GG..S",
        "........",
    ),
    # Pixel sword (Inventory / Envanter)
    "sword": (
        "......SS",
        ".....SSS",
        "....SSs.",
        ".G.SSs..",
        "..Gss...",
        "..GG....",
        ".g..G...",
        "g.......",
    ),
}

WING_ICON_MAP: dict[str, str] = {
    "long-library": "bookshelf",
    "royal-chapel": "chapel",
    "colosseum": "crt",
    "clock-tower": "gear",
    "underground-caverns": "bat",
}

WING_HEADING_FILE_MAP: dict[str, str] = {
    "long-library": "kutuphane",
    "royal-chapel": "sapel",
    "colosseum": "kolezyum",
    "clock-tower": "saat-kulesi",
    "underground-caverns": "yeralti",
}

PROJECT_WINGS_ORDER: tuple[str, ...] = (
    "long-library",
    "royal-chapel",
    "colosseum",
    "clock-tower",
    "underground-caverns",
)


def tr_upper(text: str) -> str:
    """Uppercase string with Turkish dotless/dotted I rules."""
    return "".join(_tr_upper_char(ch) for ch in text)


def upper_for_lang(text: str, lang: str) -> str:
    """Uppercase text using Turkish rules for 'tr' and standard ASCII rules for 'en'."""
    return tr_upper(text) if lang == "tr" else text.upper()


def render_icon_8x8(icon_key: str, x: int, y: int) -> list[str]:
    grid = ICONS_8X8[icon_key]
    by_color: dict[str, list[tuple[int, int]]] = {}
    for ry, row in enumerate(grid):
        for rx, ch in enumerate(row):
            col = ICON_PALETTE.get(ch, "")
            if col:
                by_color.setdefault(col, []).append((x + rx, y + ry))
    out: list[str] = []
    for col, pixels in by_color.items():
        out.extend(merge_row_runs(pixels, col))
    return out


def render_cursor_arrow(x: int, y: int, fill: str) -> list[str]:
    """Render crisp 3x5 antique-gold ▶ cursor."""
    pixels = [
        (x, y),
        (x, y + 1), (x + 1, y + 1),
        (x, y + 2), (x + 1, y + 2), (x + 2, y + 2),
        (x, y + 3), (x + 1, y + 3),
        (x, y + 4),
    ]
    return merge_row_runs(pixels, fill)


def draw_sleek_ps1_tile(
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    is_wip: bool = False,
) -> list[str]:
    """Render a sleek 2px-bevel PS1 frame for compact 162x40 (81x20 logical) directory tiles."""
    els: list[str] = []
    # 1px dark outer silhouette
    els.append(rect_el(x, y, w, h, "#03050a"))

    # 1px metallic bevel (cool silver for active, muted steel + subtle amber edge for WIP)
    bx, by, bw, bh = x + 1, y + 1, w - 2, h - 2
    if is_wip:
        top_b, left_b, bot_b, right_b, spec = "#8fa8d6", "#6c88c4", "#3d527d", "#3d527d", "#e6b84c"
        bands = ("#1a2e63", "#14244f", "#0f1c40", "#0b1430")
    else:
        top_b, left_b, bot_b, right_b, spec = "#c8d6f0", "#8ea6d6", "#526a9e", "#526a9e", "#e8f0ff"
        bands = ("#1d3da8", "#163087", "#102366", "#0b1847")

    els.append(rect_el(bx, by, bw, 1, top_b))
    els.append(rect_el(bx, by, 1, bh, left_b))
    els.append(rect_el(bx, by + bh - 1, bw, 1, bot_b))
    els.append(rect_el(bx + bw - 1, by, 1, bh, right_b))
    els.append(rect_el(bx, by, 1, 1, spec))

    # Interior stepped gradient (y=2..17 -> 16px tall)
    fx, fy, fw, fh = x + 2, y + 2, w - 4, h - 4
    n = len(bands)
    for idx, color in enumerate(bands):
        by0 = fy + (idx * fh) // n
        by1 = fy + ((idx + 1) * fh) // n
        if by1 > by0:
            els.append(rect_el(fx, by0, fw, by1 - by0, color))
    return els


def _compact_glyph_top_rows(ch: str, body: tuple[str, ...]) -> tuple[str, ...]:
    """Return a crisp 1-row upper diacritic (above a 5px body) for tight 162x40 tiles."""
    w = len(body[0])
    if ch == "Ğ":
        return (".##.",)
    if ch == "İ":
        return (".#.",)
    if ch == "Ö":
        return ("#..#",)
    if ch == "Ü":
        return ("#..#",)
    return ("." * w,)


def _compact_glyph_bot_rows(ch: str, body: tuple[str, ...]) -> tuple[str, ...]:
    w = len(body[0])
    if ch in ("Ç", "Ş"):
        return ("..#.",)
    return ("." * w,)


def render_compact_text(
    text: str,
    x: int,
    y_body_top: int,
    fill: str,
    shadow: str | None = None,
    lang: str = "tr",
) -> list[str]:
    """Render 4x5 uppercase text with 1px diacritic headroom (y_body_top-1) and 1px cedilla (y_body_top+5)."""
    pixels: list[tuple[int, int]] = []
    cx = x
    for raw_ch in text:
        ch = _tr_upper_char(raw_ch) if lang == "tr" else raw_ch.upper()
        base_ch = (
            "C" if ch == "Ç" else
            "G" if ch == "Ğ" else
            "I" if ch == "İ" else
            "O" if ch == "Ö" else
            "S" if ch == "Ş" else
            "U" if ch == "Ü" else
            ch
        )
        body = FONT_4X5_BODY[base_ch]
        top = _compact_glyph_top_rows(ch, body)
        bot = _compact_glyph_bot_rows(ch, body)
        gw = len(body[0])
        for rx, cell in enumerate(top[0]):
            if cell == "#":
                pixels.append((cx + rx, y_body_top - 1))
        for ry, row in enumerate(body):
            for rx, cell in enumerate(row):
                if cell == "#":
                    pixels.append((cx + rx, y_body_top + ry))
        for rx, cell in enumerate(bot[0]):
            if cell == "#":
                pixels.append((cx + rx, y_body_top + 5))
        cx += gw + 1

    out: list[str] = []
    if shadow is not None:
        out.extend(merge_row_runs([(px + 1, py + 1) for px, py in pixels], shadow))
    out.extend(merge_row_runs(pixels, fill))
    return out


# ---------------------------------------------------------------------------
# Language Switcher Tabs (dil-{tr,en}-{aktif,link}.svg)
# ---------------------------------------------------------------------------


def render_lang_tab_svg(label: str, *, active: bool, lang_title: str) -> str:
    """Render a compact PS1 blue-framed language switcher tab (108x36 display / 54x18 logical)."""
    lw, lh = 54, 18
    dw, dh = lw * 2, lh * 2
    text = tr_upper(label)
    tw = FONT_TINY.measure_width(text)

    if active:
        window_els = draw_ps1_window(
            0, 0, lw, lh,
            gradient_bands=("#2144ba", "#1a3696", "#132975", "#0e1e59"),
            silver_light="#dce6fa",
            silver_mid="#9ab4e8",
            silver_dark="#5670a8",
            stud_color="#e6c35c",
        )
        content_w = 5 + tw  # 3px arrow + 2px gap + text
        start_x = (lw - content_w) // 2
        content_els: list[str] = []
        # Arrow shadow + antique-gold ▶ centered against 5px cap body (rows y=7..11)
        content_els.extend(render_cursor_arrow(start_x + 1, 8, "#050a1e"))
        content_els.extend(render_cursor_arrow(start_x, 7, "#e6c35c"))
        content_els.extend(
            render_bitmap_text(text, start_x + 5, 4, FONT_TINY, "#e8f0ff", shadow="#050a1e")
        )
    else:
        window_els = draw_ps1_window(
            0, 0, lw, lh,
            gradient_bands=("#14296e", "#102159", "#0c1845", "#091233"),
            silver_light="#8fa8d6",
            silver_mid="#647eb0",
            silver_dark="#3c507a",
            stud_color="#6c88c4",
        )
        start_x = (lw - tw) // 2
        content_els = render_bitmap_text(text, start_x, 4, FONT_TINY, "#9ab4e8", shadow="#050a1e")

    title = f"Language tab: {lang_title}"
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {lw} {lh}" '
        f'width="{dw}" height="{dh}" shape-rendering="crispEdges" role="img" '
        f'aria-label="{title}">',
        f"  <title>{title}</title>",
        f'  <g id="frame" data-role="ps1-tab" data-active="{"true" if active else "false"}">',
    ]
    out.extend("    " + el for el in window_els)
    out.append("  </g>")
    out.append('  <g id="content">')
    out.extend("    " + el for el in content_els)
    out.append("  </g>")
    out.append("</svg>\n")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Sleek Clickable Repo Directory Tiles (162x40 display / 81x20 logical)
# ---------------------------------------------------------------------------


def render_repo_tile_svg(wing: dict[str, Any], lang: str, palette: dict[str, str]) -> str:
    """Render a sleek 162x40 px (81x20 logical) repo directory tile."""
    lw, lh = 81, 20
    dw, dh = lw * 2, lh * 2
    is_wip = wing["status"] == "wip"

    region_src = wing.get("short_names", wing["names"])[lang]
    region_text = upper_for_lang(region_src, lang)
    project_text = upper_for_lang(wing["project"], lang)

    # Verify both strings fit comfortably inside text zone x=14..77 (64px wide)
    rw = FONT_TINY.measure_width(region_text)
    pw = FONT_TINY.measure_width(project_text)
    if rw > 63 or pw > 63:
        raise ValueError(
            f"Repo tile text overflows 63px budget for {wing['id']} ({lang}): "
            f"{region_text!r}={rw}px, {project_text!r}={pw}px"
        )

    title = f'{wing["names"][lang]}: {wing["project"]}'
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {lw} {lh}" '
        f'width="{dw}" height="{dh}" shape-rendering="crispEdges" role="img" '
        f'aria-label="{title}">',
        f"  <title>{title}</title>",
        f'  <g id="frame" data-role="ps1-tile" data-status="{wing["status"]}">',
    ]
    out.extend("    " + el for el in draw_sleek_ps1_tile(0, 0, lw, lh, is_wip=is_wip))
    out.append("  </g>")

    # Left status pip (6x6 centered at x=5, y=7)
    out.append('  <g id="pip">')
    px, py = 5, 7
    if is_wip:
        out.append("    " + rect_el(px, py, 6, 6, palette["wip_fill"]))
        out.append("    " + rect_el(px + 2, py + 1, 1, 1, palette["wip_hatch"]))
        out.append("    " + rect_el(px + 3, py + 2, 1, 1, palette["wip_hatch"]))
        out.append("    " + rect_el(px + 1, py + 3, 1, 1, palette["wip_hatch"]))
        out.append("    " + rect_el(px + 2, py + 4, 1, 1, palette["wip_hatch"]))
        out.extend("    " + el for el in _render_solid_border(px, py, 6, 6, palette["wip_wall"]))
        out.append("    " + rect_el(px + 5, py + 1, 1, 4, palette["locked_door"]))
    else:
        out.append("    " + rect_el(px, py, 6, 6, palette["active_fill"]))
        out.append("    " + rect_el(px + 1, py + 1, 4, 1, "#4a74f5"))
        out.extend("    " + el for el in _render_solid_border(px, py, 6, 6, palette["active_wall"]))
    out.append("  </g>")

    # Text block: region subtitle (line 1, body y=4..8) + project name (line 2, body y=11..15)
    region_col = "#8aa4d6" if is_wip else "#9ab4e8"
    proj_col = "#c8d6f0" if is_wip else "#e8f0ff"
    out.append('  <g id="content">')
    out.extend("    " + el for el in render_compact_text(region_text, 14, 4, region_col, shadow="#050a1e", lang=lang))
    out.extend("    " + el for el in render_compact_text(project_text, 14, 11, proj_col, shadow="#050a1e", lang=lang))
    if is_wip:
        # Subtle right-aligned amber lock pip on line 1 edge for instant WIP recognition
        out.append("    " + rect_el(lw - 7, 5, 2, 3, palette["locked_door"]))
        out.append("    " + rect_el(lw - 7, 4, 2, 1, "#f5d782"))
    out.append("  </g>")
    out.append("</svg>\n")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# PS1 Section Heading Boxes (48px display / 24px logical height)
# ---------------------------------------------------------------------------


def render_heading_svg(
    *,
    icon_key: str,
    region_label: str,
    project_label: str | None,
    badge_label: str | None,
    is_wip: bool,
    aria_title: str,
    lang: str = "tr",
) -> str:
    """Render a crisp 24px-logical (48px-display) PS1 blue-gradient heading box."""
    lh = 24
    # Text metrics in FONT_PRIMARY (ascent=3, body=7, descent=2, total=12; text_y=6 -> body y=9..15)
    left_pad = 8
    icon_w = 8
    icon_gap = 6
    right_pad = 9

    region_up = upper_for_lang(region_label, lang)
    content_x = left_pad + icon_w + icon_gap
    cursor_x = content_x

    content_els: list[str] = []
    # Icon centered at y=8..15 (matching 7px cap body y=9..15)
    content_els.extend(render_icon_8x8(icon_key, left_pad, 8))

    # Region name in crisp silver-white
    content_els.extend(
        render_bitmap_text(region_up, cursor_x, 6, FONT_PRIMARY, "#e8f0ff", shadow="#050a1e")
    )
    cursor_x += FONT_PRIMARY.measure_width(region_up)

    if project_label:
        # Subtle colon separator in muted silver
        cursor_x += 2
        content_els.extend(
            render_bitmap_text(":", cursor_x, 6, FONT_PRIMARY, "#9ab4e8", shadow="#050a1e")
        )
        cursor_x += FONT_PRIMARY.measure_width(":") + 4

        proj_up = upper_for_lang(project_label, lang)
        proj_col = "#8fb0e8" if is_wip else "#e6c35c"
        content_els.extend(
            render_bitmap_text(proj_up, cursor_x, 6, FONT_PRIMARY, proj_col, shadow="#050a1e")
        )
        cursor_x += FONT_PRIMARY.measure_width(proj_up)

    if badge_label:
        cursor_x += 6
        badge_up = upper_for_lang(badge_label, lang)
        content_els.extend(
            render_bitmap_text(badge_up, cursor_x, 6, FONT_PRIMARY, "#e6b84c", shadow="#050a1e")
        )
        cursor_x += FONT_PRIMARY.measure_width(badge_up)

    lw = cursor_x + right_pad
    dw, dh = lw * 2, lh * 2

    if is_wip:
        window_els = draw_ps1_window(
            0, 0, lw, lh,
            gradient_bands=("#1a2e63", "#14244f", "#0f1c40", "#0b1430"),
            silver_light="#a8bde6",
            silver_mid="#738ec4",
            silver_dark="#435887",
            stud_color="#e6b84c",
        )
    else:
        window_els = draw_ps1_window(0, 0, lw, lh)

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {lw} {lh}" '
        f'width="{dw}" height="{dh}" shape-rendering="crispEdges" role="img" '
        f'aria-label="{aria_title}">',
        f"  <title>{aria_title}</title>",
        f'  <g id="frame" data-role="ps1-heading" data-status="{"wip" if is_wip else "active"}">',
    ]
    out.extend("    " + el for el in window_els)
    out.append("  </g>")
    out.append('  <g id="content">')
    out.extend("    " + el for el in content_els)
    out.append("  </g>")
    out.append("</svg>\n")
    return "\n".join(out)


def build_maps(world_path: Path, assets_dir: Path) -> list[Path]:
    world = json.loads(world_path.read_text(encoding="utf-8"))
    assets_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for lang, filename in (("tr", "harita-tr.svg"), ("en", "harita-en.svg")):
        svg_text = render_castle_map_svg(world, lang)
        target = assets_dir / filename
        target.write_text(svg_text, encoding="utf-8")
        written.append(target)
    return written


def build_ui_assets(world_path: Path, assets_dir: Path) -> list[Path]:
    world = json.loads(world_path.read_text(encoding="utf-8"))
    palette = world["palette"]
    yazi_dir = assets_dir / "yazi"
    yazi_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    wings_by_id = {w["id"]: w for w in world["wings"]}

    # 1. Language Switcher Tabs (4 files)
    tab_specs = (
        ("dil-tr-aktif.svg", "TÜRKÇE", True, "Türkçe (aktif)"),
        ("dil-tr-link.svg", "TÜRKÇE", False, "Türkçe"),
        ("dil-en-aktif.svg", "ENGLISH", True, "English (active)"),
        ("dil-en-link.svg", "ENGLISH", False, "English"),
    )
    for filename, label, active, aria in tab_specs:
        target = yazi_dir / filename
        target.write_text(
            render_lang_tab_svg(label, active=active, lang_title=aria),
            encoding="utf-8",
        )
        written.append(target)

    # 2. Sleek Clickable Repo Directory Tiles (10 files: 5 repos x TR/EN)
    for wid in PROJECT_WINGS_ORDER:
        wing = wings_by_id[wid]
        if wing["status"] not in ("active", "wip"):
            continue
        slug = wing["repo_url"].rstrip("/").rsplit("/", 1)[-1]
        for lang in ("tr", "en"):
            target = yazi_dir / f"btn-{slug}-{lang}.svg"
            target.write_text(render_repo_tile_svg(wing, lang, palette), encoding="utf-8")
            written.append(target)

    # 3. PS1 Section Heading Boxes (12 files: 5 project wings + Envanter x TR/EN)
    for wid in PROJECT_WINGS_ORDER:
        wing = wings_by_id[wid]
        file_stem = WING_HEADING_FILE_MAP[wid]
        icon_key = WING_ICON_MAP[wid]
        is_wip = wing["status"] == "wip"
        for lang in ("tr", "en"):
            region = wing["names"][lang]
            proj = wing["project"]
            badge = wing.get("badge", {}).get(lang) if is_wip else None
            aria = f"{region}: {proj}" + (f" {badge}" if badge else "")
            target = yazi_dir / f"{file_stem}-{lang}.svg"
            target.write_text(
                render_heading_svg(
                    icon_key=icon_key,
                    region_label=region,
                    project_label=proj,
                    badge_label=badge,
                    is_wip=is_wip,
                    aria_title=aria,
                    lang=lang,
                ),
                encoding="utf-8",
            )
            written.append(target)

    for lang, label in (("tr", "ENVANTER"), ("en", "INVENTORY")):
        target = yazi_dir / f"envanter-{lang}.svg"
        target.write_text(
            render_heading_svg(
                icon_key="sword",
                region_label=label,
                project_label=None,
                badge_label=None,
                is_wip=False,
                aria_title=label.title(),
                lang=lang,
            ),
            encoding="utf-8",
        )
        written.append(target)

    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build deterministic PS1 pixel SVGs from map/world.json."
    )
    parser.add_argument(
        "--world",
        type=Path,
        default=DEFAULT_WORLD_PATH,
        help="Path to world.json (default: map/world.json).",
    )
    parser.add_argument(
        "--assets-dir",
        type=Path,
        default=DEFAULT_ASSETS_DIR,
        help="Output assets directory (default: assets).",
    )
    parser.add_argument(
        "--maps-only",
        action="store_true",
        help="Build only panoramic castle map SVGs (assets/harita-tr.svg, assets/harita-en.svg).",
    )
    parser.add_argument(
        "--ui-only",
        action="store_true",
        help="Build only UI SVGs in assets/yazi/ (tabs, repo tiles, headings).",
    )
    args = parser.parse_args(argv)

    if not args.world.exists():
        print(f"ERROR: world file not found: {args.world}", file=sys.stderr)
        return 1

    written: list[Path] = []
    if args.maps_only and args.ui_only:
        written.extend(build_maps(args.world, args.assets_dir))
        written.extend(build_ui_assets(args.world, args.assets_dir))
    elif args.maps_only:
        written.extend(build_maps(args.world, args.assets_dir))
    elif args.ui_only:
        written.extend(build_ui_assets(args.world, args.assets_dir))
    else:
        written.extend(build_maps(args.world, args.assets_dir))
        written.extend(build_ui_assets(args.world, args.assets_dir))

    for path in written:
        rel = path.relative_to(REPO_ROOT) if path.is_relative_to(REPO_ROOT) else path
        size_kb = path.stat().st_size / 1024.0
        print(f"BUILT: {rel} ({size_kb:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
