#!/usr/bin/env python3
"""Schema, spatial integrity, and graph connectivity validator for map/world.json.

Uses Python 3 standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_WORLD_PATH = REPO_ROOT / "map" / "world.json"
DEFAULT_ASSETS_DIR = REPO_ROOT / "assets"

HEX_COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
REPO_URL_RE = re.compile(r"^https://github\.com/order-afk/[A-Za-z0-9_.-]+$")

VALID_STATUSES = {"hub", "active", "wip", "sealed"}
VALID_LAYERS = {"normal", "inverted"}
VALID_DOOR_TYPES = {"open", "locked", "sealed"}
VALID_PASSAGE_KINDS = {"corridor", "shaft"}
VALID_ALIGNS = {"start", "middle", "end"}

EXPECTED_CURRENT_WINGS = {
    "castle-keep",
    "royal-chapel",
    "long-library",
    "colosseum",
    "clock-tower",
    "underground-caverns",
}
EXPECTED_SEALED_WINGS = {
    "alchemy-lab",
    "outer-wall",
    "cellar",
    "catacombs",
}

REQUIRED_PALETTE_KEYS = {
    "void",
    "active_fill",
    "active_wall",
    "corridor_fill",
    "corridor_wall",
    "annex_fill",
    "annex_wall",
    "wip_fill",
    "wip_wall",
    "locked_door",
    "sealed_fill",
    "sealed_wall",
    "sealed_door",
    "save_fill",
    "save_wall",
    "gold_accent",
    "silver_bevel",
}

FORBIDDEN_PRIVATE_TERMS = ("classcove", "ikinci beyin", "ikinci-beyin")

WING_SYMBOLS = {
    "castle-keep": "K",
    "royal-chapel": "R",
    "clock-tower": "W",
    "colosseum": "E",
    "long-library": "L",
    "underground-caverns": "U",
    "alchemy-lab": "a",
    "outer-wall": "o",
    "cellar": "m",
    "catacombs": "c",
}


@dataclass(frozen=True)
class CellOwner:
    region_id: str
    entity_id: str
    kind: str  # "wing" | "annex" | "save" | "corridor" | "shaft"
    status: str  # "hub" | "active" | "wip" | "sealed" | "annex" | "save" | "passage"
    symbol: str


class ValidationErrorCollector:
    def __init__(self) -> None:
        self.errors: list[str] = []

    def add(self, msg: str) -> None:
        self.errors.append(msg)

    def ok(self) -> bool:
        return not self.errors


def _boxes_overlap(a: dict[str, int], b: dict[str, int]) -> bool:
    return not (
        a["x"] + a["w"] <= b["x"]
        or b["x"] + b["w"] <= a["x"]
        or a["y"] + a["h"] <= b["y"]
        or b["y"] + b["h"] <= a["y"]
    )


def _check_rect(
    rect: dict[str, Any],
    label: str,
    cols: int,
    rows: int,
    errs: ValidationErrorCollector,
) -> list[tuple[int, int]]:
    for key in ("x", "y", "w", "h"):
        if key not in rect or not isinstance(rect[key], int):
            errs.add(f"{label}: missing or non-integer '{key}'")
            return []
    x, y, w, h = rect["x"], rect["y"], rect["w"], rect["h"]
    if w < 1 or h < 1:
        errs.add(f"{label}: width and height must be >= 1 (got {w}x{h})")
        return []
    if x < 0 or y < 0 or x + w > cols or y + h > rows:
        errs.add(
            f"{label}: rect ({x},{y},{w}x{h}) exceeds grid bounds {cols}x{rows}"
        )
        return []
    return [(cx, cy) for cy in range(y, y + h) for cx in range(x, x + w)]


def validate_schema(
    world: dict[str, Any],
) -> tuple[ValidationErrorCollector, dict[tuple[int, int], CellOwner], dict[str, Any]]:
    errs = ValidationErrorCollector()
    raw_text = json.dumps(world, ensure_ascii=False).lower()
    for term in FORBIDDEN_PRIVATE_TERMS:
        if term in raw_text:
            errs.add(f"Invariant violation: forbidden private term '{term}' found in world.json")

    for section in ("schema_version", "meta", "viewport", "palette", "wings", "passages", "doorways"):
        if section not in world:
            errs.add(f"Missing required top-level section '{section}'")
    if not errs.ok():
        return errs, {}, {}

    # 1. Viewport validation
    vp = world["viewport"]
    for key in (
        "logical_width",
        "logical_height",
        "scale",
        "display_width",
        "display_height",
        "cell_size",
        "grid_cols",
        "grid_rows",
        "grid_offset_x",
        "grid_offset_y",
    ):
        if key not in vp or not isinstance(vp[key], int):
            errs.add(f"viewport: missing or non-integer '{key}'")
    if errs.ok():
        if vp["logical_width"] * vp["scale"] != vp["display_width"]:
            errs.add("viewport: display_width != logical_width * scale")
        if vp["logical_height"] * vp["scale"] != vp["display_height"]:
            errs.add("viewport: display_height != logical_height * scale")
        if vp["grid_offset_x"] + vp["grid_cols"] * vp["cell_size"] > vp["logical_width"]:
            errs.add("viewport: grid overflows logical_width")
        if vp["grid_offset_y"] + vp["grid_rows"] * vp["cell_size"] > vp["logical_height"]:
            errs.add("viewport: grid overflows logical_height")

    cols = int(vp.get("grid_cols", 0))
    rows = int(vp.get("grid_rows", 0))
    cell_size = int(vp.get("cell_size", 8))
    off_x = int(vp.get("grid_offset_x", 0))
    off_y = int(vp.get("grid_offset_y", 0))
    log_w = int(vp.get("logical_width", 0))
    log_h = int(vp.get("logical_height", 0))

    # 2. Palette validation
    palette = world["palette"]
    if not isinstance(palette, dict):
        errs.add("palette: must be an object")
    else:
        missing_colors = REQUIRED_PALETTE_KEYS - set(palette.keys())
        if missing_colors:
            errs.add(f"palette: missing required keys {sorted(missing_colors)}")
        for k, v in palette.items():
            if not isinstance(v, str) or not HEX_COLOR_RE.match(v):
                errs.add(f"palette.{k}: invalid hex color '{v}'")

    # 3. Meta / HUD TR & EN validation
    meta = world["meta"]
    supported_layers = set(meta.get("supported_layers", []))
    if "normal" not in supported_layers or "inverted" not in supported_layers:
        errs.add("meta.supported_layers: must include both 'normal' and 'inverted'")
    for lang in ("tr", "en"):
        if not meta.get("title", {}).get(lang):
            errs.add(f"meta.title.{lang}: missing")
        if not meta.get("hud", {}).get(lang, {}).get("header"):
            errs.add(f"meta.hud.{lang}.header: missing")

    # 4. Wings, Annexes, Save Rooms, Passages -> Cell occupation map
    cell_map: dict[tuple[int, int], CellOwner] = {}
    seen_ids: set[str] = set()
    wing_ids_by_status: dict[str, set[str]] = {s: set() for s in VALID_STATUSES}
    all_wing_ids: set[str] = set()
    wing_cells: dict[str, set[tuple[int, int]]] = {}
    save_room_parents: dict[str, tuple[str, tuple[int, int]]] = {}
    label_boxes: dict[str, list[tuple[str, dict[str, int]]]] = {"tr": [], "en": []}
    afk_markers: list[tuple[int, int]] = []

    def register_id(entity_id: str, context: str) -> None:
        if not isinstance(entity_id, str) or not entity_id:
            errs.add(f"{context}: id must be a non-empty string")
            return
        if entity_id in seen_ids:
            errs.add(f"{context}: duplicate id '{entity_id}'")
        seen_ids.add(entity_id)

    def occupy_cell(coord: tuple[int, int], owner: CellOwner) -> None:
        if coord in cell_map:
            prev = cell_map[coord]
            errs.add(
                f"Overlapping cell {coord}: '{owner.region_id}' ({owner.entity_id}) "
                f"collides with '{prev.region_id}' ({prev.entity_id})"
            )
            return
        cell_map[coord] = owner

    def validate_labels(entity_id: str, labels: Any) -> None:
        if not isinstance(labels, dict):
            errs.add(f"{entity_id}: missing 'labels' object")
            return
        for lang in ("tr", "en"):
            lbl = labels.get(lang)
            if not isinstance(lbl, dict):
                errs.add(f"{entity_id}.labels.{lang}: missing")
                continue
            if lbl.get("align") not in VALID_ALIGNS:
                errs.add(f"{entity_id}.labels.{lang}.align: invalid '{lbl.get('align')}'")
            lines = lbl.get("lines")
            if not isinstance(lines, list) or not lines or not all(isinstance(s, str) and s.strip() for s in lines):
                errs.add(f"{entity_id}.labels.{lang}.lines: must be non-empty list of strings")
            box = lbl.get("box")
            if not isinstance(box, dict) or not all(isinstance(box.get(k), int) for k in ("x", "y", "w", "h")):
                errs.add(f"{entity_id}.labels.{lang}.box: must define integer x, y, w, h")
                continue
            if box["w"] <= 0 or box["h"] <= 0:
                errs.add(f"{entity_id}.labels.{lang}.box: non-positive dimensions")
            if (
                box["x"] < 0
                or box["y"] < 0
                or box["x"] + box["w"] > log_w
                or box["y"] + box["h"] > log_h
            ):
                errs.add(
                    f"{entity_id}.labels.{lang}.box: {box} exceeds logical viewport {log_w}x{log_h}"
                )
            label_boxes[lang].append((entity_id, box))

    for wing in world["wings"]:
        wid = wing.get("id", "<missing>")
        register_id(wid, "wing")
        all_wing_ids.add(wid)

        status = wing.get("status")
        if status not in VALID_STATUSES:
            errs.add(f"wing '{wid}': invalid status '{status}'")
        else:
            wing_ids_by_status[status].add(wid)

        layer = wing.get("layer")
        if layer not in VALID_LAYERS or layer not in supported_layers:
            errs.add(f"wing '{wid}': invalid layer '{layer}'")

        names = wing.get("names", {})
        for lang in ("tr", "en"):
            if not isinstance(names.get(lang), str) or not names[lang].strip():
                errs.add(f"wing '{wid}': missing names.{lang}")

        # URL and project rules
        repo_url = wing.get("repo_url")
        if status in ("active", "wip"):
            if not isinstance(repo_url, str) or not REPO_URL_RE.match(repo_url):
                errs.add(
                    f"wing '{wid}' ({status}): requires valid https://github.com/order-afk/... repo_url, got {repo_url!r}"
                )
            if not isinstance(wing.get("project"), str) or not wing["project"].strip():
                errs.add(f"wing '{wid}' ({status}): requires non-empty 'project'")
            for lang in ("tr", "en"):
                if not wing.get("tagline", {}).get(lang):
                    errs.add(f"wing '{wid}' ({status}): missing tagline.{lang}")
        elif status == "hub":
            if "repo_url" in wing and wing["repo_url"] is not None:
                errs.add(
                    f"wing '{wid}' (hub): repo_url must only appear on active/wip wings"
                )
            if not isinstance(wing.get("project"), str) or not wing["project"].strip():
                errs.add(f"wing '{wid}' (hub): requires non-empty 'project'")
            for lang in ("tr", "en"):
                if not wing.get("tagline", {}).get(lang):
                    errs.add(f"wing '{wid}' (hub): missing tagline.{lang}")
        elif status == "sealed":
            for forbidden_url_key in ("repo_url", "url", "release_url", "project"):
                if forbidden_url_key in wing and wing[forbidden_url_key] is not None:
                    errs.add(
                        f"wing '{wid}' (sealed): '{forbidden_url_key}' is forbidden on sealed wings"
                    )

        if status == "wip":
            badge = wing.get("badge", {})
            if badge.get("tr") != "[YAPIMDA]" or badge.get("en") != "[WIP]":
                errs.add(f"wing '{wid}' (wip): badge must have tr='[YAPIMDA]' and en='[WIP]'")

        validate_labels(wid, wing.get("labels"))

        # Chambers
        chambers = wing.get("chambers", [])
        if not isinstance(chambers, list) or not chambers:
            errs.add(f"wing '{wid}': must have at least one chamber")
        wing_cells[wid] = set()
        sym = WING_SYMBOLS.get(wid, "?")
        for ch in chambers:
            cid = ch.get("id", "<missing>")
            register_id(cid, f"wing '{wid}' chamber")
            coords = _check_rect(ch, f"chamber '{cid}'", cols, rows, errs)
            for coord in coords:
                occupy_cell(coord, CellOwner(cid, wid, "wing", str(status), sym))
                wing_cells[wid].add(coord)

        # Save Room
        if "save_room" in wing and wing["save_room"] is not None:
            sr = wing["save_room"]
            srid = sr.get("id", "<missing>")
            register_id(srid, f"wing '{wid}' save_room")
            if not isinstance(sr.get("x"), int) or not isinstance(sr.get("y"), int):
                errs.add(f"save_room '{srid}': x and y must be integers")
            else:
                sx, sy = sr["x"], sr["y"]
                if not (0 <= sx < cols and 0 <= sy < rows):
                    errs.add(f"save_room '{srid}': ({sx},{sy}) out of bounds")
                else:
                    occupy_cell((sx, sy), CellOwner(srid, wid, "save", "save", "S"))
                    save_room_parents[srid] = (wid, (sx, sy))

        # Markers
        for marker in wing.get("markers", []):
            mx, my = marker.get("x"), marker.get("y")
            if not isinstance(mx, int) or not isinstance(my, int):
                errs.add(f"wing '{wid}' marker: invalid coordinates")
            elif (mx, my) not in wing_cells[wid]:
                errs.add(f"wing '{wid}' marker ({mx},{my}) is not inside its own chambers")
            elif marker.get("type") == "afk_cursor":
                afk_markers.append((mx, my))

        # Annexes
        for annex in wing.get("annexes", []):
            aid = annex.get("id", "<missing>")
            register_id(aid, f"wing '{wid}' annex")
            if annex.get("layer") not in VALID_LAYERS:
                errs.add(f"annex '{aid}': invalid layer '{annex.get('layer')}'")
            aurl = annex.get("repo_url")
            if not isinstance(aurl, str) or not REPO_URL_RE.match(aurl):
                errs.add(f"annex '{aid}': requires valid https://github.com/order-afk/... repo_url")
            for lang in ("tr", "en"):
                if not annex.get("names", {}).get(lang):
                    errs.add(f"annex '{aid}': missing names.{lang}")
            validate_labels(aid, annex.get("labels"))
            wing_cells[aid] = set()
            for ach in annex.get("chambers", []):
                acid = ach.get("id", "<missing>")
                register_id(acid, f"annex '{aid}' chamber")
                coords = _check_rect(ach, f"annex chamber '{acid}'", cols, rows, errs)
                for coord in coords:
                    occupy_cell(coord, CellOwner(acid, aid, "annex", "annex", "D"))
                    wing_cells[aid].add(coord)

    # Check expected 10 wings
    missing_current = EXPECTED_CURRENT_WINGS - all_wing_ids
    missing_sealed = EXPECTED_SEALED_WINGS - all_wing_ids
    if missing_current:
        errs.add(f"Missing expected current wings: {sorted(missing_current)}")
    if missing_sealed:
        errs.add(f"Missing expected sealed wings: {sorted(missing_sealed)}")
    if wing_ids_by_status["sealed"] != EXPECTED_SEALED_WINGS:
        errs.add(
            f"Sealed wings mismatch: expected {sorted(EXPECTED_SEALED_WINGS)}, "
            f"got {sorted(wing_ids_by_status['sealed'])}"
        )

    # 5. Passages (corridors & vertical shafts)
    for passage in world["passages"]:
        pid = passage.get("id", "<missing>")
        register_id(pid, "passage")
        kind = passage.get("kind")
        if kind not in VALID_PASSAGE_KINDS:
            errs.add(f"passage '{pid}': invalid kind '{kind}'")
        if passage.get("layer") not in VALID_LAYERS:
            errs.add(f"passage '{pid}': invalid layer '{passage.get('layer')}'")
        coords = _check_rect(passage, f"passage '{pid}'", cols, rows, errs)
        sym = "|" if kind == "shaft" else "="
        for coord in coords:
            occupy_cell(coord, CellOwner(pid, pid, str(kind), "passage", sym))

    # 6. Label non-overlap checks (label vs label AND label vs occupied cells)
    for lang in ("tr", "en"):
        boxes = label_boxes[lang]
        for i in range(len(boxes)):
            id_a, box_a = boxes[i]
            for j in range(i + 1, len(boxes)):
                id_b, box_b = boxes[j]
                if _boxes_overlap(box_a, box_b):
                    errs.add(
                        f"Label overlap ({lang}): '{id_a}' {box_a} overlaps '{id_b}' {box_b}"
                    )
            # Check against every occupied cell's logical bounding box
            for (cx, cy), owner in cell_map.items():
                cell_box = {
                    "x": off_x + cx * cell_size,
                    "y": off_y + cy * cell_size,
                    "w": cell_size,
                    "h": cell_size,
                }
                if _boxes_overlap(box_a, cell_box):
                    errs.add(
                        f"Label-cell overlap ({lang}): label '{id_a}' {box_a} overlaps "
                        f"cell ({cx},{cy}) owned by '{owner.region_id}'"
                    )

    # 7. Doorways validation & adjacency graph construction
    adjacency_all: dict[tuple[int, int], set[tuple[int, int]]] = {c: set() for c in cell_map}
    adjacency_open: dict[tuple[int, int], set[tuple[int, int]]] = {c: set() for c in cell_map}

    # Internal adjacency within the same region_id (same chamber or passage rectangle)
    for (cx, cy), owner in cell_map.items():
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (cx + dx, cy + dy)
            if nb in cell_map and cell_map[nb].region_id == owner.region_id:
                adjacency_all[(cx, cy)].add(nb)
                adjacency_open[(cx, cy)].add(nb)

    seen_door_pairs: set[frozenset[tuple[int, int]]] = set()
    save_room_connected: dict[str, bool] = {srid: False for srid in save_room_parents}

    for door in world["doorways"]:
        did = door.get("id", "<missing>")
        register_id(did, "doorway")
        dtype = door.get("type")
        if dtype not in VALID_DOOR_TYPES:
            errs.add(f"doorway '{did}': invalid type '{dtype}'")
            continue
        frm = door.get("from")
        to = door.get("to")
        if (
            not isinstance(frm, list)
            or not isinstance(to, list)
            or len(frm) != 2
            or len(to) != 2
            or not all(isinstance(v, int) for v in (*frm, *to))
        ):
            errs.add(f"doorway '{did}': 'from' and 'to' must be [x, y] integer pairs")
            continue
        c1 = (frm[0], frm[1])
        c2 = (to[0], to[1])
        if abs(c1[0] - c2[0]) + abs(c1[1] - c2[1]) != 1:
            errs.add(f"doorway '{did}': cells {c1} and {c2} are not orthogonally adjacent")
            continue
        if c1 not in cell_map or c2 not in cell_map:
            errs.add(f"doorway '{did}': connects non-existent grid cell ({c1} -> {c2})")
            continue
        pair = frozenset((c1, c2))
        if pair in seen_door_pairs:
            errs.add(f"doorway '{did}': duplicate doorway between {c1} and {c2}")
            continue
        seen_door_pairs.add(pair)

        o1, o2 = cell_map[c1], cell_map[c2]
        if o1.region_id == o2.region_id:
            errs.add(f"doorway '{did}': redundant doorway inside same chamber '{o1.region_id}'")
            continue

        # Semantic doorway checks across wing boundaries
        if o1.entity_id != o2.entity_id:
            statuses = {o1.status, o2.status}
            if "sealed" in statuses and dtype != "sealed":
                errs.add(
                    f"doorway '{did}': boundary into sealed wing ({o1.entity_id} <-> {o2.entity_id}) "
                    f"must have type='sealed', got '{dtype}'"
                )
            if "wip" in statuses and dtype != "locked":
                errs.add(
                    f"doorway '{did}': boundary into wip wing ({o1.entity_id} <-> {o2.entity_id}) "
                    f"must have type='locked', got '{dtype}'"
                )

        # Track Save Room connections to parent wing
        for sr_owner, other_owner in ((o1, o2), (o2, o1)):
            if sr_owner.kind == "save":
                parent_wing = save_room_parents[sr_owner.region_id][0]
                if other_owner.kind == "wing" and other_owner.entity_id == parent_wing and dtype == "open":
                    save_room_connected[sr_owner.region_id] = True

        adjacency_all[c1].add(c2)
        adjacency_all[c2].add(c1)
        if dtype == "open":
            adjacency_open[c1].add(c2)
            adjacency_open[c2].add(c1)

    for srid, is_connected in save_room_connected.items():
        if not is_connected:
            errs.add(f"save_room '{srid}': must have an open doorway directly to its owning wing")

    # 8. BFS connectivity from castle-keep
    start_cells = wing_cells.get("castle-keep", set())
    if not start_cells:
        errs.add("BFS failed: 'castle-keep' has no cells")
        return errs, cell_map, {}

    def run_bfs(adj: dict[tuple[int, int], set[tuple[int, int]]]) -> set[tuple[int, int]]:
        start = next(iter(start_cells))
        visited: set[tuple[int, int]] = {start}
        q: deque[tuple[int, int]] = deque([start])
        while q:
            cur = q.popleft()
            for nxt in adj[cur]:
                if nxt not in visited:
                    visited.add(nxt)
                    q.append(nxt)
        return visited

    reached_all = run_bfs(adjacency_all)
    unreached_cells = set(cell_map.keys()) - reached_all
    if unreached_cells:
        unreached_regions = sorted({cell_map[c].region_id for c in unreached_cells})
        errs.add(
            f"BFS from castle-keep did not reach {len(unreached_cells)} cells "
            f"in regions: {unreached_regions}"
        )

    reached_entities = {cell_map[c].entity_id for c in reached_all}
    for req_wing in sorted(EXPECTED_CURRENT_WINGS | EXPECTED_SEALED_WINGS):
        if req_wing not in reached_entities:
            errs.add(f"BFS from castle-keep failed to reach wing '{req_wing}'")
    if "etona-data" not in reached_entities:
        errs.add("BFS from castle-keep failed to reach annex 'etona-data'")

    # Open-only BFS must reach all active/hub wings, etona-data annex, and all save rooms
    reached_open = run_bfs(adjacency_open)
    reached_open_entities = {cell_map[c].entity_id for c in reached_open}
    for active_wing in sorted(wing_ids_by_status["hub"] | wing_ids_by_status["active"]):
        if active_wing not in reached_open_entities:
            errs.add(
                f"Open-doorway BFS from castle-keep failed to reach active/hub wing '{active_wing}'"
            )
    if "etona-data" not in reached_open_entities:
        errs.add("Open-doorway BFS from castle-keep failed to reach annex 'etona-data'")
    for srid, (_, coord) in save_room_parents.items():
        if coord not in reached_open:
            errs.add(f"Open-doorway BFS from castle-keep failed to reach save_room '{srid}'")

    summary = {
        "cols": cols,
        "rows": rows,
        "total_cells": len(cell_map),
        "reached_cells": len(reached_all),
        "current_wings": len(wing_ids_by_status["hub"] | wing_ids_by_status["active"] | wing_ids_by_status["wip"]),
        "sealed_wings": len(wing_ids_by_status["sealed"]),
        "save_rooms": len(save_room_parents),
        "passages": len(world["passages"]),
        "doorways": len(world["doorways"]),
        "afk_markers": set(afk_markers),
    }
    return errs, cell_map, summary


def render_ascii_preview(
    cell_map: dict[tuple[int, int], CellOwner],
    summary: dict[str, Any],
) -> str:
    cols = summary["cols"]
    rows = summary["rows"]
    afk_markers: set[tuple[int, int]] = summary["afk_markers"]

    lines: list[str] = []
    header = "    " + "".join(str(c // 10) if c % 5 == 0 else " " for c in range(cols))
    subhdr = "    " + "".join(str(c % 10) if c % 5 == 0 else "·" for c in range(cols))
    lines.append(header)
    lines.append(subhdr)
    lines.append("   +" + "-" * cols + "+")

    for y in range(rows):
        row_chars: list[str] = []
        for x in range(cols):
            if (x, y) in afk_markers:
                row_chars.append("@")
            elif (x, y) in cell_map:
                row_chars.append(cell_map[(x, y)].symbol)
            else:
                row_chars.append(" ")
        lines.append(f"{y:2d} |" + "".join(row_chars) + "|")

    lines.append("   +" + "-" * cols + "+")
    lines.append(
        "Legend: K=Castle Keep (@=AFK)  R=Royal Chapel  W=Clock Tower [WIP]  "
        "E=Colosseum  D=etona-data  L=Long Library  U=Underground Caverns"
    )
    lines.append(
        "        a=Alchemy Lab  o=Outer Wall  m=Cellar  c=Catacombs (lowercase=sealed)  "
        "S=Save Room  ==Corridor  |=Shaft"
    )
    return "\n".join(lines)


def _svg_local_tag(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _parse_int_rect(el: ET.Element, label: str, errs: ValidationErrorCollector) -> dict[str, int] | None:
    vals: dict[str, int] = {}
    for attr in ("x", "y", "width", "height"):
        raw = el.get(attr)
        if raw is None:
            errs.add(f"{label}: <rect> missing '{attr}'")
            return None
        try:
            fval = float(raw)
        except ValueError:
            errs.add(f"{label}: <rect> non-numeric {attr}={raw!r}")
            return None
        if not fval.is_integer():
            errs.add(f"{label}: <rect> non-integer {attr}={raw!r}")
            return None
        vals[attr] = int(fval)
    return {"x": vals["x"], "y": vals["y"], "w": vals["width"], "h": vals["height"]}


def _union_boxes(rects: list[dict[str, int]]) -> dict[str, int]:
    x0 = min(r["x"] for r in rects)
    y0 = min(r["y"] for r in rects)
    x1 = max(r["x"] + r["w"] for r in rects)
    y1 = max(r["y"] + r["h"] for r in rects)
    return {"x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0}


def _rect_touches_box_edge(seg: dict[str, int], box: dict[str, int]) -> bool:
    """Return True if a 1px orthogonal segment touches the outer edge of `box` without overlapping it."""
    if _boxes_overlap(seg, box):
        return False
    sx0, sy0, sx1, sy1 = seg["x"], seg["y"], seg["x"] + seg["w"], seg["y"] + seg["h"]
    bx0, by0, bx1, by1 = box["x"], box["y"], box["x"] + box["w"], box["y"] + box["h"]
    # Touching left/right edge
    if (sx1 == bx0 or sx0 == bx1) and not (sy1 <= by0 or sy0 >= by1):
        return True
    # Touching top/bottom edge
    if (sy1 == by0 or sy0 == by1) and not (sx1 <= bx0 or sx0 >= bx1):
        return True
    return False


def _point_on_box_perimeter(px: int, py: int, box: dict[str, int]) -> bool:
    bx0, by0 = box["x"], box["y"]
    bx1, by1 = box["x"] + box["w"], box["y"] + box["h"]
    on_vertical = (px == bx0 or px == bx1 or px == bx1 - 1) and (by0 <= py <= by1)
    on_horizontal = (py == by0 or py == by1 or py == by1 - 1) and (bx0 <= px <= bx1)
    return on_vertical or on_horizontal


def validate_maps(
    world: dict[str, Any],
    assets_dir: Path,
) -> tuple[ValidationErrorCollector, dict[str, Any]]:
    errs = ValidationErrorCollector()
    vp = world["viewport"]
    lw, lh = int(vp["logical_width"]), int(vp["logical_height"])
    dw, dh = int(vp["display_width"]), int(vp["display_height"])
    cell = int(vp["cell_size"])
    off_x, off_y = int(vp["grid_offset_x"]), int(vp["grid_offset_y"])

    # Expected entity -> list of chamber pixel boxes
    entity_room_boxes: dict[str, list[dict[str, int]]] = {}
    for wing in world["wings"]:
        wid = wing["id"]
        entity_room_boxes[wid] = [
            {
                "x": off_x + ch["x"] * cell,
                "y": off_y + ch["y"] * cell,
                "w": ch["w"] * cell,
                "h": ch["h"] * cell,
            }
            for ch in wing["chambers"]
        ]
        for annex in wing.get("annexes", []):
            aid = annex["id"]
            entity_room_boxes[aid] = [
                {
                    "x": off_x + ach["x"] * cell,
                    "y": off_y + ach["y"] * cell,
                    "w": ach["w"] * cell,
                    "h": ach["h"] * cell,
                }
                for ach in annex["chambers"]
            ]

    stats_by_lang: dict[str, Any] = {}

    for lang, filename in (("tr", "harita-tr.svg"), ("en", "harita-en.svg")):
        svg_path = assets_dir / filename
        if not svg_path.exists():
            errs.add(f"{filename}: file not found at {svg_path}")
            continue

        raw_svg = svg_path.read_text(encoding="utf-8")
        if "<text" in raw_svg or "@font-face" in raw_svg or "fonts.googleapis.com" in raw_svg:
            errs.add(f"{filename}: forbidden <text> or external font reference detected")

        try:
            root = ET.fromstring(raw_svg)
        except ET.ParseError as exc:
            errs.add(f"{filename}: invalid SVG XML: {exc}")
            continue

        if _svg_local_tag(root.tag) != "svg":
            errs.add(f"{filename}: root tag is not <svg>")
            continue

        # Root attributes check
        expected_vb = f"0 0 {lw} {lh}"
        if root.get("viewBox") != expected_vb:
            errs.add(f"{filename}: viewBox={root.get('viewBox')!r}, expected {expected_vb!r}")
        if root.get("width") != str(dw) or root.get("height") != str(dh):
            errs.add(
                f"{filename}: size={root.get('width')}x{root.get('height')}, expected {dw}x{dh}"
            )
        if root.get("shape-rendering") != "crispEdges":
            errs.add(f"{filename}: shape-rendering must be 'crispEdges'")

        # 1. Assert every <rect> strictly stays inside viewBox bounds
        total_rects = 0
        for el in root.iter():
            if _svg_local_tag(el.tag) != "rect":
                continue
            total_rects += 1
            r = _parse_int_rect(el, filename, errs)
            if r is None:
                continue
            if r["w"] <= 0 or r["h"] <= 0:
                errs.add(f"{filename}: non-positive <rect> dimensions {r}")
            if r["x"] < 0 or r["y"] < 0 or r["x"] + r["w"] > lw or r["y"] + r["h"] > lh:
                errs.add(
                    f"{filename}: <rect> {r} exceeds viewBox 0..{lw} x 0..{lh}"
                )

        # Index groups by id
        groups_by_id: dict[str, ET.Element] = {}
        for el in root.iter():
            if _svg_local_tag(el.tag) == "g" and el.get("id"):
                groups_by_id[el.get("id", "")] = el

        def group_rects(gid: str) -> list[dict[str, int]]:
            g = groups_by_id.get(gid)
            if g is None:
                return []
            rects: list[dict[str, int]] = []
            for child in g.iter():
                if _svg_local_tag(child.tag) == "rect":
                    r = _parse_int_rect(child, f"{filename}#{gid}", errs)
                    if r is not None:
                        rects.append(r)
            return rects

        # 2. Extract HUD boxes and map inner frame bevel walls
        hud_boxes: dict[str, dict[str, int]] = {}
        for hud_id in ("hud-top", "hud-bottom"):
            hrects = group_rects(hud_id)
            if not hrects:
                errs.add(f"{filename}: missing or empty group '{hud_id}'")
            else:
                hud_boxes[hud_id] = _union_boxes(hrects)

        map_vp_g = groups_by_id.get("map-viewport")
        map_bevel_obstacles: list[tuple[str, dict[str, int]]] = []
        if map_vp_g is None or not map_vp_g.get("data-bbox"):
            errs.add(f"{filename}: missing 'map-viewport' group")
        else:
            mx, my, mw, mh = (int(v) for v in map_vp_g.get("data-bbox", "").split(","))
            # 3px outer PS1 bevel walls around map viewport
            map_bevel_obstacles.extend([
                ("map-bevel-top", {"x": mx, "y": my, "w": mw, "h": 3}),
                ("map-bevel-bottom", {"x": mx, "y": my + mh - 3, "w": mw, "h": 3}),
                ("map-bevel-left", {"x": mx, "y": my, "w": 3, "h": mh}),
                ("map-bevel-right", {"x": mx + mw - 3, "y": my, "w": 3, "h": mh}),
            ])

        # 3. Extract all room & passage bounding boxes from actual SVG <rect> geometry
        room_obstacles: list[tuple[str, dict[str, int]]] = []
        for gid, g_el in groups_by_id.items():
            if gid.startswith("room-") or gid.startswith("passage-"):
                r_list = group_rects(gid)
                if r_list:
                    room_obstacles.append((gid, _union_boxes(r_list)))

        # 4. Extract all nameplates and validate zero clipping + 0px intersection
        nameplate_boxes: dict[str, dict[str, int]] = {}
        for entity_id in sorted(entity_room_boxes.keys()):
            np_gid = f"nameplate-{entity_id}"
            np_rects = group_rects(np_gid)
            if not np_rects:
                errs.add(f"{filename}: missing nameplate group '{np_gid}'")
                continue
            np_box = _union_boxes(np_rects)
            nameplate_boxes[entity_id] = np_box

            # Verify every glyph rect (past background & 5 border rects) stays strictly inside inner box
            # Background is index 0, border rects are indices 1..5
            inner_box = {
                "x": np_box["x"] + 1,
                "y": np_box["y"] + 1,
                "w": np_box["w"] - 2,
                "h": np_box["h"] - 2,
            }
            for glyph_rect in np_rects[6:]:
                if (
                    glyph_rect["x"] < inner_box["x"]
                    or glyph_rect["y"] < inner_box["y"]
                    or glyph_rect["x"] + glyph_rect["w"] > inner_box["x"] + inner_box["w"]
                    or glyph_rect["y"] + glyph_rect["h"] > inner_box["y"] + inner_box["h"]
                ):
                    errs.add(
                        f"{filename}: glyph rect {glyph_rect} clips outside nameplate '{entity_id}' interior {inner_box}"
                    )

            # Check 0px overlap with HUD bars and map viewport bevel
            for hud_id, hbox in hud_boxes.items():
                if _boxes_overlap(np_box, hbox):
                    errs.add(
                        f"{filename}: nameplate '{entity_id}' {np_box} overlaps {hud_id} {hbox}"
                    )
            for bev_id, bbox in map_bevel_obstacles:
                if _boxes_overlap(np_box, bbox):
                    errs.add(
                        f"{filename}: nameplate '{entity_id}' {np_box} overlaps {bev_id} {bbox}"
                    )

            # Check 0px overlap with every room, save room, annex, corridor, and vertical shaft
            for obs_id, obox in room_obstacles:
                if _boxes_overlap(np_box, obox):
                    errs.add(
                        f"{filename}: nameplate '{entity_id}' {np_box} overlaps '{obs_id}' {obox}"
                    )

        # Check 0px overlap between every pair of nameplates
        np_ids = sorted(nameplate_boxes.keys())
        for i in range(len(np_ids)):
            for j in range(i + 1, len(np_ids)):
                a, b = np_ids[i], np_ids[j]
                if _boxes_overlap(nameplate_boxes[a], nameplate_boxes[b]):
                    errs.add(
                        f"{filename}: nameplate '{a}' {nameplate_boxes[a]} overlaps "
                        f"nameplate '{b}' {nameplate_boxes[b]}"
                    )

        # 5. Validate every leader line touches its nameplate edge and target room cleanly
        for entity_id, np_box in nameplate_boxes.items():
            lgid = f"leader-{entity_id}"
            lg_el = groups_by_id.get(lgid)
            if lg_el is None:
                errs.add(f"{filename}: missing leader line group '{lgid}'")
                continue
            lrects = group_rects(lgid)
            if len(lrects) < 2:
                errs.add(f"{filename}: leader '{lgid}' must contain at least one segment and anchor pixel")
                continue

            # Last rect is the 1x1 anchor dot; preceding rects are orthogonal leader segments
            segments = lrects[:-1]
            anchor = lrects[-1]
            if anchor["w"] != 1 or anchor["h"] != 1:
                errs.add(f"{filename}: leader '{lgid}' anchor pixel must be 1x1, got {anchor}")

            touches_np = False
            touches_target = False
            target_boxes = entity_room_boxes[entity_id]

            for seg in segments:
                if seg["w"] != 1 and seg["h"] != 1:
                    errs.add(f"{filename}: leader '{lgid}' segment {seg} is not 1px orthogonal")
                if _boxes_overlap(seg, np_box):
                    errs.add(f"{filename}: leader '{lgid}' segment {seg} intrudes inside its own nameplate {np_box}")
                if _rect_touches_box_edge(seg, np_box):
                    touches_np = True
                # Verify segment does not cross any other nameplate
                for other_id, other_box in nameplate_boxes.items():
                    if other_id != entity_id and _boxes_overlap(seg, other_box):
                        errs.add(
                            f"{filename}: leader '{lgid}' segment {seg} crosses nameplate '{other_id}' {other_box}"
                        )
                # Check if segment endpoint reaches the anchor point
                ax, ay = anchor["x"], anchor["y"]
                if (
                    seg["x"] <= ax <= seg["x"] + seg["w"]
                    and seg["y"] <= ay <= seg["y"] + seg["h"]
                ):
                    if any(_point_on_box_perimeter(ax, ay, tb) for tb in target_boxes):
                        touches_target = True

            if not touches_np:
                errs.add(
                    f"{filename}: leader '{lgid}' does not cleanly touch edge of nameplate '{entity_id}' {np_box}"
                )
            if not touches_target:
                errs.add(
                    f"{filename}: leader '{lgid}' anchor ({anchor['x']},{anchor['y']}) does not cleanly touch "
                    f"target room perimeter for '{entity_id}'"
                )

        stats_by_lang[lang] = {
            "file": filename,
            "rects": total_rects,
            "nameplates": len(nameplate_boxes),
            "rooms_checked": len(room_obstacles),
        }

    return errs, stats_by_lang


EXPECTED_UI_SVGS = (
    # Language tabs
    "dil-tr-aktif.svg",
    "dil-tr-link.svg",
    "dil-en-aktif.svg",
    "dil-en-link.svg",
    # 5 repo directory tiles x TR/EN (no castle-keep, no sealed wings)
    "btn-farabi-tr.svg",
    "btn-farabi-en.svg",
    "btn-prosona-tr.svg",
    "btn-prosona-en.svg",
    "btn-etona-tr.svg",
    "btn-etona-en.svg",
    "btn-wrenvox-tr.svg",
    "btn-wrenvox-en.svg",
    "btn-bt-gps-deck-tr.svg",
    "btn-bt-gps-deck-en.svg",
    # 6 section headings x TR/EN
    "kutuphane-tr.svg",
    "kutuphane-en.svg",
    "sapel-tr.svg",
    "sapel-en.svg",
    "kolezyum-tr.svg",
    "kolezyum-en.svg",
    "saat-kulesi-tr.svg",
    "saat-kulesi-en.svg",
    "yeralti-tr.svg",
    "yeralti-en.svg",
    "envanter-tr.svg",
    "envanter-en.svg",
)


def validate_assets(
    world: dict[str, Any],
    assets_dir: Path,
) -> tuple[ValidationErrorCollector, list[dict[str, Any]]]:
    """Validate all generated SVGs in assets/ and assets/yazi/ and build dimension manifest."""
    errs = ValidationErrorCollector()
    manifest: list[dict[str, Any]] = []
    yazi_dir = assets_dir / "yazi"

    # 1. Check no obsolete Goudy Text or duplicate dark/light SVGs remain
    if yazi_dir.exists():
        actual_files = {p.name for p in yazi_dir.iterdir() if p.is_file()}
        expected_set = set(EXPECTED_UI_SVGS)
        unexpected = sorted(actual_files - expected_set)
        for name in unexpected:
            errs.add(f"assets/yazi/{name}: unexpected/obsolete file remains")
        missing = sorted(expected_set - actual_files)
        for name in missing:
            errs.add(f"assets/yazi/{name}: missing expected generated SVG")

        for forbidden_slug in ("castle-keep", "alchemy-lab", "outer-wall", "cellar", "catacombs"):
            for name in actual_files:
                if name.startswith("btn-") and forbidden_slug in name:
                    errs.add(f"assets/yazi/{name}: button forbidden for non-repo wing '{forbidden_slug}'")
    else:
        errs.add(f"Missing directory: {yazi_dir}")

    # 2. Validate panoramic map SVGs + all UI SVGs
    all_targets: list[tuple[Path, str]] = [
        (assets_dir / "harita-tr.svg", "map"),
        (assets_dir / "harita-en.svg", "map"),
    ]
    for name in EXPECTED_UI_SVGS:
        all_targets.append((yazi_dir / name, "ui"))

    for svg_path, kind in all_targets:
        rel = svg_path.relative_to(REPO_ROOT) if svg_path.is_relative_to(REPO_ROOT) else svg_path
        if not svg_path.exists():
            errs.add(f"{rel}: file not found")
            continue

        raw_svg = svg_path.read_text(encoding="utf-8")
        if "<text" in raw_svg or "@font-face" in raw_svg or "fonts.googleapis.com" in raw_svg:
            errs.add(f"{rel}: forbidden <text> or external font reference detected")

        try:
            root = ET.fromstring(raw_svg)
        except ET.ParseError as exc:
            errs.add(f"{rel}: invalid SVG XML: {exc}")
            continue

        if _svg_local_tag(root.tag) != "svg":
            errs.add(f"{rel}: root tag is not <svg>")
            continue
        if root.get("shape-rendering") != "crispEdges":
            errs.add(f"{rel}: shape-rendering must be 'crispEdges'")

        vb = root.get("viewBox", "").split()
        if len(vb) != 4:
            errs.add(f"{rel}: invalid viewBox={root.get('viewBox')!r}")
            continue
        vx, vy, lw, lh = (int(v) for v in vb)
        if vx != 0 or vy != 0 or lw <= 0 or lh <= 0:
            errs.add(f"{rel}: unexpected viewBox origin/size {vb}")
            continue

        dw = int(root.get("width", "0"))
        dh = int(root.get("height", "0"))
        if dw != lw * 2 or dh != lh * 2:
            errs.add(f"{rel}: expected 2x display size {lw*2}x{lh*2}, got {dw}x{dh}")

        # Every <rect> strictly inside viewBox
        rect_count = 0
        for el in root.iter():
            if _svg_local_tag(el.tag) != "rect":
                continue
            rect_count += 1
            r = _parse_int_rect(el, str(rel), errs)
            if r is None:
                continue
            if r["w"] <= 0 or r["h"] <= 0:
                errs.add(f"{rel}: non-positive <rect> {r}")
            if r["x"] < 0 or r["y"] < 0 or r["x"] + r["w"] > lw or r["y"] + r["h"] > lh:
                errs.add(f"{rel}: <rect> {r} exceeds viewBox 0..{lw} x 0..{lh}")

        # For UI SVGs, verify content & pip stay strictly inside frame interior borders
        if kind == "ui":
            name = svg_path.name
            if name.startswith("btn-"):
                if dw != 162 or dh != 40:
                    errs.add(f"{rel}: repo tile must be exactly 162x40, got {dw}x{dh}")
                pad_x, pad_y = 2, 2  # 2px sleek bevel frame
            else:
                pad_x, pad_y = 3, 3  # 3px standard PS1 frame (outer + bevel + inner rim)
                if not name.startswith("dil-") and not (44 <= dh <= 48):
                    errs.add(f"{rel}: heading height must be 44-48px, got {dh}px")

            inner_box = {"x": pad_x, "y": pad_y, "w": lw - pad_x * 2, "h": lh - pad_y * 2}
            for el in root.iter():
                if _svg_local_tag(el.tag) == "g" and el.get("id") in ("content", "pip"):
                    gid = el.get("id", "")
                    for child in el.iter():
                        if _svg_local_tag(child.tag) != "rect":
                            continue
                        r = _parse_int_rect(child, f"{rel}#{gid}", errs)
                        if r is None:
                            continue
                        if (
                            r["x"] < inner_box["x"]
                            or r["y"] < inner_box["y"]
                            or r["x"] + r["w"] > inner_box["x"] + inner_box["w"]
                            or r["y"] + r["h"] > inner_box["y"] + inner_box["h"]
                        ):
                            errs.add(
                                f"{rel}#{gid}: rect {r} clips/collides with border interior {inner_box}"
                            )

        manifest.append(
            {
                "path": str(rel),
                "kind": kind,
                "width": dw,
                "height": dh,
                "rects": rect_count,
                "bytes": svg_path.stat().st_size,
            }
        )

    return errs, manifest


def format_manifest_table(manifest: list[dict[str, Any]]) -> str:
    lines = [
        f"{'PATH':<38} {'W':>4} {'H':>4} {'RECTS':>6} {'KB':>6}",
        "-" * 62,
    ]
    for item in manifest:
        kb = item["bytes"] / 1024.0
        lines.append(
            f"{item['path']:<38} {item['width']:>4} {item['height']:>4} {item['rects']:>6} {kb:>6.1f}"
        )
    return "\n".join(lines)


EXPECTED_ROOM_GIFS = (
    "kutuphane.gif",
    "sapel.gif",
    "kolezyum.gif",
    "saat-kulesi.gif",
    "yeralti.gif",
)

EXPECTED_INVENTORY_PNGS = (
    "kirbac.png",
    "hancer.png",
    "hac.png",
    "pelerin.png",
    "buyu-kitabi.png",
)

EXPECTED_REPO_SLUGS = (
    "farabi",
    "prosona",
    "etona",
    "wrenvox",
    "bt-gps-deck",
)

EXPECTED_ROOM_SLUG_TO_GIF = {
    "farabi": "kutuphane.gif",
    "prosona": "sapel.gif",
    "etona": "kolezyum.gif",
    "wrenvox": "saat-kulesi.gif",
    "bt-gps-deck": "yeralti.gif",
}

IMG_TAG_RE = re.compile(r'<img\b[^>]*>', re.IGNORECASE)
ATTR_RE = re.compile(r'\b(src|width|alt)\s*=\s*"([^"]*)"', re.IGNORECASE)
TILE_LINK_RE = re.compile(
    r'<a\s+href="([^"]+)">\s*<img\s+src="assets/yazi/btn-([a-z0-9-]+)-(tr|en)\.svg"\s+width="(\d+)"',
    re.IGNORECASE,
)
ROOM_HEADING_RE = re.compile(
    r'<h2\s+id="([a-z0-9-]+)">\s*<a\s+href="([^"]+)">\s*<img\s+src="assets/yazi/[^"]+\.svg"',
    re.IGNORECASE,
)
GIF_LINK_RE = re.compile(
    r'<a\s+href="([^"]+)">\s*<img\s+src="assets/([a-z0-9-]+\.gif)"',
    re.IGNORECASE,
)


def validate_readmes(
    assets_dir: Path,
    repo_root: Path = REPO_ROOT,
) -> tuple[ValidationErrorCollector, dict[str, Any]]:
    errs = ValidationErrorCollector()
    stats: dict[str, Any] = {}

    # Ensure preserved GIFs and PNGs exist on disk
    for fname in (*EXPECTED_ROOM_GIFS, *EXPECTED_INVENTORY_PNGS):
        if not (assets_dir / fname).exists():
            errs.add(f"assets/{fname}: preserved asset is missing on disk")

    forbidden_substrings = (
        "shields.io",
        "github-readme-stats",
        "-koyu.svg",
        "dil-cizgi",
        "taht-odasi.gif",
        "<picture",
        *FORBIDDEN_PRIVATE_TERMS,
    )

    for readme_name, lang, expected_other_readme in (
        ("README.md", "tr", "README.en.md"),
        ("README.en.md", "en", "README.md"),
    ):
        rpath = repo_root / readme_name
        if not rpath.exists():
            errs.add(f"{readme_name}: file not found")
            continue

        text = rpath.read_text(encoding="utf-8")
        low = text.lower()

        for bad in forbidden_substrings:
            if bad in low:
                errs.add(f"{readme_name}: forbidden reference '{bad}' found")

        if f'href="{expected_other_readme}"' not in text:
            errs.add(f"{readme_name}: missing language tab link to {expected_other_readme}")

        # Verify hero map reference
        expected_map = f"assets/harita-{lang}.svg"
        if expected_map not in text:
            errs.add(f"{readme_name}: missing hero map '{expected_map}'")

        # Verify every <img> SVG exists and has exact matching width attribute
        svg_count = 0
        referenced_srcs: set[str] = set()
        for m in IMG_TAG_RE.finditer(text):
            attrs = {k.lower(): v for k, v in ATTR_RE.findall(m.group(0))}
            src = attrs.get("src", "")
            width_str = attrs.get("width", "")
            referenced_srcs.add(src)
            if not src.startswith("assets/"):
                errs.add(f"{readme_name}: unexpected non-local img src '{src}'")
                continue
            target = repo_root / src
            if not target.exists():
                errs.add(f"{readme_name}: referenced image '{src}' does not exist")
                continue
            if src.endswith(".svg"):
                svg_count += 1
                try:
                    svg_root = ET.fromstring(target.read_text(encoding="utf-8"))
                except ET.ParseError as exc:
                    errs.add(f"{readme_name}: invalid SVG XML in '{src}': {exc}")
                    continue
                actual_w = svg_root.get("width", "")
                if width_str != actual_w:
                    errs.add(
                        f"{readme_name}: '{src}' width=\"{width_str}\" does not match SVG width=\"{actual_w}\""
                    )

        # Verify all 5 directory strip tiles link to in-page #<slug> anchors
        tile_matches = TILE_LINK_RE.findall(text)
        found_slugs: list[str] = []
        for href, slug, tile_lang, tile_w in tile_matches:
            found_slugs.append(slug)
            expected_anchor = f"#{slug}"
            if href != expected_anchor:
                errs.add(
                    f"{readme_name}: directory tile '{slug}' links to '{href}', expected '{expected_anchor}'"
                )
            if tile_lang != lang:
                errs.add(
                    f"{readme_name}: directory tile '{slug}' uses lang '{tile_lang}', expected '{lang}'"
                )
            if tile_w != "162":
                errs.add(
                    f"{readme_name}: directory tile '{slug}' width={tile_w}, expected 162"
                )
        if set(found_slugs) != set(EXPECTED_REPO_SLUGS) or len(found_slugs) != len(EXPECTED_REPO_SLUGS):
            errs.add(
                f"{readme_name}: directory strip slugs mismatch: got {found_slugs}, expected {list(EXPECTED_REPO_SLUGS)}"
            )

        # Verify every #<slug> target has a matching <h2 id="<slug>"> linking to its GitHub repo
        heading_links = dict(ROOM_HEADING_RE.findall(text))
        for slug in EXPECTED_REPO_SLUGS:
            expected_url = f"https://github.com/order-afk/{slug}"
            if slug not in heading_links:
                errs.add(f"{readme_name}: missing <h2 id=\"{slug}\"> heading anchor")
            elif heading_links[slug] != expected_url:
                errs.add(
                    f"{readme_name}: <h2 id=\"{slug}\"> links to '{heading_links[slug]}', expected '{expected_url}'"
                )

        # Verify every room GIF links directly to its GitHub repo
        gif_links = {gif: href for href, gif in GIF_LINK_RE.findall(text)}
        for slug, gif in EXPECTED_ROOM_SLUG_TO_GIF.items():
            expected_url = f"https://github.com/order-afk/{slug}"
            if gif not in gif_links:
                errs.add(f"{readme_name}: room GIF 'assets/{gif}' is not wrapped in a repo link")
            elif gif_links[gif] != expected_url:
                errs.add(
                    f"{readme_name}: room GIF 'assets/{gif}' links to '{gif_links[gif]}', expected '{expected_url}'"
                )

        # Verify all 5 room GIFs and 5 inventory PNGs are referenced
        for gif in EXPECTED_ROOM_GIFS:
            if f"assets/{gif}" not in referenced_srcs:
                errs.add(f"{readme_name}: missing room GIF 'assets/{gif}'")
        for png in EXPECTED_INVENTORY_PNGS:
            if f"assets/{png}" not in referenced_srcs:
                errs.add(f"{readme_name}: missing inventory PNG 'assets/{png}'")

        stats[readme_name] = {
            "svgs": svg_count,
            "tiles": len(found_slugs),
            "gifs": len(EXPECTED_ROOM_GIFS),
            "pngs": len(EXPECTED_INVENTORY_PNGS),
        }

    return errs, stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate map/world.json castle schema, graph connectivity, SVGs, and READMEs."
    )
    parser.add_argument(
        "--stage",
        choices=("schema", "maps", "assets", "readmes", "all"),
        default="all",
        help="Validation stage to run (default: all).",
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
        help="Assets directory containing generated SVGs (default: assets).",
    )
    parser.add_argument(
        "--no-preview",
        action="store_true",
        help="Skip ASCII grid preview output.",
    )
    args = parser.parse_args(argv)

    if not args.world.exists():
        print(f"ERROR: world file not found: {args.world}", file=sys.stderr)
        return 1

    try:
        world = json.loads(args.world.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: invalid JSON in {args.world}: {exc}", file=sys.stderr)
        return 1

    if args.stage in ("schema", "all"):
        errs, cell_map, summary = validate_schema(world)
        if not errs.ok():
            print(f"FAIL [schema]: {len(errs.errors)} error(s) in {args.world}:", file=sys.stderr)
            for msg in errs.errors:
                print(f"  - {msg}", file=sys.stderr)
            return 1

        print(
            f"OK [schema]: {args.world.relative_to(REPO_ROOT) if args.world.is_relative_to(REPO_ROOT) else args.world} "
            f"— {summary['current_wings']} current wings + {summary['sealed_wings']} sealed wings, "
            f"{summary['save_rooms']} save rooms, {summary['passages']} passages, "
            f"{summary['doorways']} doorways, {summary['reached_cells']}/{summary['total_cells']} cells reachable from castle-keep."
        )
        if not args.no_preview and args.stage == "schema":
            print()
            print(render_ascii_preview(cell_map, summary))

    if args.stage in ("maps", "all"):
        map_errs, map_stats = validate_maps(world, args.assets_dir)
        if not map_errs.ok():
            print(f"FAIL [maps]: {len(map_errs.errors)} error(s):", file=sys.stderr)
            for msg in map_errs.errors:
                print(f"  - {msg}", file=sys.stderr)
            return 1

        parts = [
            f"{info['file']} ({info['rects']} rects, {info['nameplates']} nameplates, 0 overlaps)"
            for info in map_stats.values()
        ]
        print(f"OK [maps]: " + " | ".join(parts))

    if args.stage in ("assets", "all"):
        asset_errs, manifest = validate_assets(world, args.assets_dir)
        if not asset_errs.ok():
            print(f"FAIL [assets]: {len(asset_errs.errors)} error(s):", file=sys.stderr)
            for msg in asset_errs.errors:
                print(f"  - {msg}", file=sys.stderr)
            return 1

        print(f"OK [assets]: {len(manifest)} generated SVGs validated (0 clips, 0 obsolete files).")
        if args.stage == "assets":
            print()
            print(format_manifest_table(manifest))

    if args.stage in ("readmes", "all"):
        rm_errs, rm_stats = validate_readmes(args.assets_dir)
        if not rm_errs.ok():
            print(f"FAIL [readmes]: {len(rm_errs.errors)} error(s):", file=sys.stderr)
            for msg in rm_errs.errors:
                print(f"  - {msg}", file=sys.stderr)
            return 1

        parts = [
            f"{name} ({info['svgs']} SVGs exact-width, {info['tiles']} repo tiles, {info['gifs']} GIFs, {info['pngs']} PNGs)"
            for name, info in rm_stats.items()
        ]
        print("OK [readmes]: " + " | ".join(parts))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
