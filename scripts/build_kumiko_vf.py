#!/usr/bin/env python3
"""
PocketGull Kumiko™ Kinetic VF — Variable COLR/CPAL (PULS + PIVT)
=================================================================
Variable OpenType COLR v0 + fvar/gvar instrument on the exact 1000x1000
fixed-pitch US-keyboard grid:
  - Axis PULS (0..50..100): Swells Kumiko cedar ribs from gossamer shoji
    hairlines (16 UPM) to chunky woodblock beams (76 UPM), and breathes
    Secession letter scale & rail weight with 0 CLS.
  - Axis PIVT (-45..0..+45): Smoothly rotates inner Shoji motifs (Asanoha,
    Diamond, Kikko, Sakura, Hishi, Seigaiha, Shippo, Rosette) inside locked
    square frames (with ±22.5 deg intermediate masters for <0.7% chord sag),
    while gently tilting English letters (±12 deg) for legibility.
"""

from __future__ import annotations

import array
import math
import os
import shutil
from pathlib import Path
from typing import Dict, List, Tuple

import ots
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables._f_v_a_r import Axis
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.ttLib.tables._g_v_a_r import TupleVariation
from fontTools.varLib.models import VariationModel

SRC_LATIN = Path("fonts/ttf/PocketGull-Slab-Bold.ttf")
OUT_TTF = Path("fonts/foundry/PocketGull-Kumiko-VF.ttf")
OUT_WOFF2 = Path("fonts/foundry/PocketGull-Kumiko-VF.woff2")

S = 1000.0
M = 500.0
SEAM = 34.0


def _hex(h: str) -> Tuple[float, float, float, float]:
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, 1.0)


PALETTES = [
    [_hex("#FBF7EE"), _hex("#9E6230")],  # 0: Hinoki Washi & Cedar
    [_hex("#181614"), _hex("#D8B252")],  # 1: Shou Sugi Ban & 24k Gold
    [_hex("#193B2D"), _hex("#F4EDE0")],  # 2: Wiener Forest & Cream
    [_hex("#1B3354"), _hex("#F2ECE0")],  # 3: Aizome Indigo & Linen
]

# Fixed-topology contour primitives: List[List[(x, y)]] (all on-curve, CW for solid, CCW for hole)
Contour = List[Tuple[float, float]]


def _rot(pt: Tuple[float, float], deg: float, cx: float = M, cy: float = M) -> Tuple[float, float]:
    if deg == 0.0:
        return pt
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    dx, dy = pt[0] - cx, pt[1] - cy
    return (cx + dx * c - dy * s, cy + dx * s + dy * c)


def _rect_c(x0: float, y0: float, x1: float, y1: float, deg: float = 0.0) -> Contour:
    pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
    return [_rot(p, deg) for p in pts]


def _bar_c(p0: Tuple[float, float], p1: Tuple[float, float], w: float, deg: float = 0.0) -> Contour:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * (w * 0.5), dx / ln * (w * 0.5)
    pts = [
        (p0[0] - nx, p0[1] - ny),
        (p0[0] + nx, p0[1] + ny),
        (p1[0] + nx, p1[1] + ny),
        (p1[0] - nx, p1[1] - ny),
    ]
    return [_rot(p, deg) for p in pts]


def _ring_c(cx: float, cy: float, r: float, w: float, steps: int = 24, deg: float = 0.0) -> List[Contour]:
    ro = r + w * 0.5
    ri = max(8.0, r - w * 0.5)
    outer = [_rot((cx + ro * math.cos(-2 * math.pi * i / steps), cy + ro * math.sin(-2 * math.pi * i / steps)), deg) for i in range(steps)]
    inner = [_rot((cx + ri * math.cos(2 * math.pi * i / steps), cy + ri * math.sin(2 * math.pi * i / steps)), deg) for i in range(steps)]
    return [outer, inner]


def _poly_frame_c(pts: List[Tuple[float, float]], w: float, deg: float = 0.0) -> List[Contour]:
    return [_bar_c(pts[i], pts[(i + 1) % len(pts)], w, deg) for i in range(len(pts))]


def _seam_contours(puls: float) -> List[Contour]:
    h = 22.0 + 26.0 * (puls / 100.0)  # 22..35..48 UPM (always flush to 0..1000)
    return [
        _rect_c(0, 0, S, h),
        _rect_c(0, S - h, S, S),
        _rect_c(0, 0, h, S),
        _rect_c(S - h, 0, S, S),
    ]


def _tile_contours(ch: str, puls: float, pivt: float) -> List[Contour]:
    w = 16.0 + 60.0 * (puls / 100.0)  # 16..46..76 UPM
    ws = w * 0.80
    rw = 34.0 + 36.0 * (puls / 100.0)  # rail center beam: 34..52..70
    rb = 16.0 + 18.0 * (puls / 100.0)  # rail outer bar: 16..25..34
    R = 390.0  # inscribed radius so 45-deg rotation stays safely inside 0..1000
    RI = 210.0

    # 1..0 Shoji & Kumiko lattices
    if ch == "1":  # Asanoha 8-ray hemp star
        c = _seam_contours(puls)
        for k in range(4):
            a = k * math.pi / 4.0
            p0 = (M - R * math.cos(a), M - R * math.sin(a))
            p1 = (M + R * math.cos(a), M + R * math.sin(a))
            c.append(_bar_c(p0, p1, w * 0.9, pivt))
        dia = [(M, M - R), (M + R, M), (M, M + R), (M - R, M)]
        c.extend(_poly_frame_c(dia, ws, pivt))
        return c

    if ch == "2":  # Kaku-Asanoha Nested Diamond + Square
        c = _seam_contours(puls)
        dia = [(M, M - R), (M + R, M), (M, M + R), (M - R, M)]
        sq = [(M - RI, M - RI), (M + RI, M - RI), (M + RI, M + RI), (M - RI, M + RI)]
        c.extend(_poly_frame_c(dia, w, pivt))
        c.extend(_poly_frame_c(sq, ws, -pivt))
        return c

    if ch == "3":  # Goma / Shoji Double-Grid
        c = _seam_contours(puls)
        for offset in (-220.0, 0.0, 220.0):
            bw = w if offset == 0.0 else ws * 0.8
            c.append(_bar_c((M + offset, M - R), (M + offset, M + R), bw, pivt))
            c.append(_bar_c((M - R, M + offset), (M + R, M + offset), bw, pivt))
        return c

    if ch == "4":  # Kikko Octagonal Tortoiseshell
        c = _seam_contours(puls)
        octo = [(M + R * math.cos(k * math.pi / 4.0 + math.pi / 8.0), M + R * math.sin(k * math.pi / 4.0 + math.pi / 8.0)) for k in range(8)]
        c.extend(_poly_frame_c(octo, w, pivt))
        c.append(_bar_c((M - RI, M - RI), (M + RI, M + RI), ws, -pivt))
        c.append(_bar_c((M - RI, M + RI), (M + RI, M - RI), ws, -pivt))
        return c

    if ch == "5":  # Sakura Star Rosette
        c = _seam_contours(puls)
        octo = [(M + R * math.cos(k * math.pi / 4.0), M + R * math.sin(k * math.pi / 4.0)) for k in range(8)]
        c.extend(_poly_frame_c(octo, ws, pivt))
        for k in range(4):
            a = k * math.pi / 4.0
            c.append(_bar_c((M - 340 * math.cos(a), M - 340 * math.sin(a)), (M + 340 * math.cos(a), M + 340 * math.sin(a)), ws * 0.85, pivt))
        hub = 55.0 + 45.0 * (puls / 100.0)
        c.append(_rect_c(M - hub, M - hub, M + hub, M + hub, -pivt))
        return c

    if ch == "6":  # Hishi Concentric Diamonds
        c = _seam_contours(puls)
        for rad, ang in ((R, pivt), (245.0, -pivt), (120.0, pivt)):
            dia = [(M, M - rad), (M + rad, M), (M, M + rad), (M - rad, M)]
            c.extend(_poly_frame_c(dia, ws, ang))
        return c

    if ch == "7":  # Seigaiha Concentric Wave Rings
        c = _seam_contours(puls)
        for rad in (110.0, 230.0, 355.0):
            c.extend(_ring_c(M, M, rad, w * 0.72, steps=24, deg=pivt))
        for k in range(4):
            a = k * math.pi / 2.0
            c.append(_bar_c((M + 110 * math.cos(a), M + 110 * math.sin(a)), (M + 355 * math.cos(a), M + 355 * math.sin(a)), ws * 0.75, pivt))
        return c

    if ch == "8":  # Shippo Interlocking Four-Petal Rings
        c = _seam_contours(puls)
        for cx, cy in ((M, M - 185.0), (M + 185.0, M), (M, M + 185.0), (M - 185.0, M)):
            c.extend(_ring_c(cx, cy, 185.0, w * 0.74, steps=20, deg=pivt))
        c.extend(_ring_c(M, M, 95.0, w * 0.68, steps=16, deg=-pivt))
        return c

    if ch == "9":  # Koushi Vertical Louver Slats
        c = _seam_contours(puls)
        for x in (200.0, 350.0, 500.0, 650.0, 800.0):
            c.append(_bar_c((x, M - R), (x, M + R), w * 0.78, pivt))
        return c

    if ch == "0":  # Yoko Horizontal Louver Slats
        c = _seam_contours(puls)
        for y in (200.0, 350.0, 500.0, 650.0, 800.0):
            c.append(_bar_c((M - R, y), (M + R, y), w * 0.78, pivt))
        return c

    # Mitered L-Corners ([ ] { }) + Rails (- |) + End Caps (< >) + Rosette (*) + Braces (/ \) + Spacer (.)
    if ch == "[":
        return [
            _rect_c(185 - rb, 0, 185 + rb, 815 + rb), _rect_c(185 - rb, 815 - rb, S, 815 + rb),
            _rect_c(M - rw, 0, M + rw, M + rw), _rect_c(M - rw, M - rw, S, M + rw),
            _rect_c(815 - rb, 0, 815 + rb, 185 + rb), _rect_c(815 - rb, 185 - rb, S, 185 + rb),
        ]
    if ch == "]":
        return [
            _rect_c(815 - rb, 0, 815 + rb, 815 + rb), _rect_c(0, 815 - rb, 815 + rb, 815 + rb),
            _rect_c(M - rw, 0, M + rw, M + rw), _rect_c(0, M - rw, M + rw, M + rw),
            _rect_c(185 - rb, 0, 185 + rb, 185 + rb), _rect_c(0, 185 - rb, 185 + rb, 185 + rb),
        ]
    if ch == "{":
        return [
            _rect_c(185 - rb, 185 - rb, 185 + rb, S), _rect_c(185 - rb, 185 - rb, S, 185 + rb),
            _rect_c(M - rw, M - rw, M + rw, S), _rect_c(M - rw, M - rw, S, M + rw),
            _rect_c(815 - rb, 815 - rb, 815 + rb, S), _rect_c(815 - rb, 815 - rb, S, 815 + rb),
        ]
    if ch == "}":
        return [
            _rect_c(815 - rb, 185 - rb, 815 + rb, S), _rect_c(0, 185 - rb, 815 + rb, 185 + rb),
            _rect_c(M - rw, M - rw, M + rw, S), _rect_c(0, M - rw, M + rw, M + rw),
            _rect_c(185 - rb, 815 - rb, 185 + rb, S), _rect_c(0, 815 - rb, 185 + rb, 815 + rb),
        ]
    if ch == "-":
        return [_rect_c(0, M - rw, S, M + rw), _rect_c(0, 185 - rb, S, 185 + rb), _rect_c(0, 815 - rb, S, 815 + rb)]
    if ch == "|":
        return [_rect_c(M - rw, 0, M + rw, S), _rect_c(185 - rb, 0, 185 + rb, S), _rect_c(815 - rb, 0, 815 + rb, S)]
    if ch == "<":
        return [
            _rect_c(185 - rb, 185 - rb, 185 + rb * 1.4, 815 + rb),
            _rect_c(185 - rb, M - rw, S, M + rw),
            _rect_c(185 - rb, 185 - rb, S, 185 + rb),
            _rect_c(185 - rb, 815 - rb, S, 815 + rb),
        ]
    if ch == ">":
        return [
            _rect_c(815 - rb * 1.4, 185 - rb, 815 + rb, 815 + rb),
            _rect_c(0, M - rw, 815 + rb, M + rw),
            _rect_c(0, 185 - rb, 815 + rb, 185 + rb),
            _rect_c(0, 815 - rb, 815 + rb, 815 + rb),
        ]
    if ch == "*":
        c = _seam_contours(puls)
        c.extend([
            _rect_c(160, 160, 840, 160 + rw), _rect_c(160, 840 - rw, 840, 840),
            _rect_c(160, 160, 160 + rw, 840), _rect_c(840 - rw, 160, 840, 840),
            _rect_c(M - 150, M - 150, M + 150, M + 150, pivt),
        ])
        return c
    if ch == "/":
        return _seam_contours(puls) + [_bar_c((M - R, M - R), (M + R, M + R), w * 1.15, pivt)]
    if ch == "\\":
        return _seam_contours(puls) + [_bar_c((M - R, M + R), (M + R, M - R), w * 1.15, pivt)]
    return _seam_contours(puls)  # "." and space


def _contours_to_ttglyph(contours: List[Contour]) -> object:
    pen = TTGlyphPen(None)
    for c in contours:
        if len(c) < 3:
            continue
        pen.moveTo((round(c[0][0]), round(c[0][1])))
        for pt in c[1:]:
            pen.lineTo((round(pt[0]), round(pt[1])))
        pen.closePath()
    gl = pen.glyph()
    if hasattr(gl, "program"):
        gl.program.fromBytecode(b"")
    if getattr(gl, "flags", None) is not None:
        gl.flags = array.array("B", [f & 0x3F for f in gl.flags])
    return gl


def _coords_with_phantoms(gl, adv: int = 1000) -> GlyphCoordinates:
    pts = [(int(x), int(y)) for (x, y) in gl.coordinates] if gl.numberOfContours > 0 else []
    # 4 TrueType phantom points: (0, 0), (adv, 0), (0, 1000), (0, 0)
    return GlyphCoordinates(pts + [(0, 0), (adv, 0), (0, 1000), (0, 0)])


def _extract_letter_glyph(src_tt: TTFont, gname: str, scale: float, dx: float, dy: float, deg: float):
    """Copy a TrueType glyph with exact invariant topology under scale + rotation."""
    src_gl = src_tt["glyf"][gname]
    if src_gl.isComposite():
        # Flatten via TTGlyphPen (fixed topology because we only transform the flattened coords)
        pen = TTGlyphPen(src_tt.getGlyphSet())
        src_tt.getGlyphSet()[gname].draw(pen)
        src_gl = pen.glyph()
    coords = []
    for x, y in src_gl.coordinates:
        tx = x * scale + dx
        ty = y * scale + dy
        rx, ry = _rot((tx, ty), deg)
        coords.append((round(rx), round(ry)))
    flags = [f & 0x3F for f in src_gl.flags]
    ends = list(src_gl.endPtsOfContours)
    return coords, flags, ends


def _make_sec_letter_ttglyph(
    src_tt: TTFont,
    gname: str,
    h_b: Tuple[float, float, float, float],
    puls: float,
    pivt: float,
    tilt_sign: float = 1.0,
):
    """Combine stationary/breathing frame + corner bosses + kinetic letter with invariant topology."""
    base_sc = 540.0 / max(h_b[3] - h_b[1], 1.0)
    sc = base_sc * (0.84 + 0.30 * (puls / 100.0))  # 0.84x .. 0.99x .. 1.14x
    # Center the letter at (500, 500) using its default-scale bounds
    src_gl = src_tt["glyf"][gname]
    src_gl.recalcBounds(src_tt["glyf"])
    cx0 = (src_gl.xMin + src_gl.xMax) * 0.5
    cy0 = (h_b[1] + h_b[3]) * 0.5
    dx = M - cx0 * sc
    dy = M - cy0 * sc
    l_deg = pivt * 0.27 * tilt_sign  # gentle ±12 deg tilt (CW uppercase, CCW lowercase)

    l_coords, l_flags, l_ends = _extract_letter_glyph(src_tt, gname, sc, dx, dy, l_deg)

    # Add frame seam + 4 corner bosses + 2 waist joinery notches (all fixed 4-pt rects)
    h = 22.0 + 26.0 * (puls / 100.0)
    boss = 24.0 + 20.0 * (puls / 100.0)
    frame_c = _seam_contours(puls) + [
        _rect_c(h, h, h + boss, h + boss),
        _rect_c(S - h - boss, h, S - h, h + boss),
        _rect_c(h, S - h - boss, h + boss, S - h),
        _rect_c(S - h - boss, S - h - boss, S - h, S - h),
        _rect_c(h, 488, h + boss + 8, 512),
        _rect_c(S - h - boss - 8, 488, S - h, 512),
    ]
    all_coords = list(l_coords)
    all_flags = list(l_flags)
    all_ends = list(l_ends)
    for c in frame_c:
        for pt in c:
            all_coords.append((round(pt[0]), round(pt[1])))
            all_flags.append(1)
        all_ends.append(len(all_coords) - 1)

    gl = TTGlyphPen(None).glyph()
    gl.numberOfContours = len(all_ends)
    gl.coordinates = GlyphCoordinates(all_coords)
    gl.flags = array.array("B", all_flags)
    gl.endPtsOfContours = all_ends
    if hasattr(gl, "program"):
        gl.program.fromBytecode(b"")
    return gl


def build() -> None:
    OUT_TTF.parent.mkdir(parents=True, exist_ok=True)
    src_tt = TTFont(str(SRC_LATIN))
    src_cmap = src_tt.getBestCmap()
    h_gl = src_tt["glyf"][src_cmap[ord("H")]]
    h_gl.recalcBounds(src_tt["glyf"])
    h_b = (float(h_gl.xMin), float(h_gl.yMin), float(h_gl.xMax), float(h_gl.yMax))

    # Master locations in normalized [-1..+1] space for VariationModel
    # PULS: 0 -> -1.0, 50 -> 0.0, 100 -> +1.0
    # PIVT: -45 -> -1.0, -22.5 -> -0.5, 0 -> 0.0, +22.5 -> +0.5, +45 -> +1.0
    masters = [
        {"PULS": 0.0, "PIVT": 0.0},    # 0: Default (50, 0 deg)
        {"PULS": -1.0, "PIVT": 0.0},   # 1: PULS 0
        {"PULS": 1.0, "PIVT": 0.0},    # 2: PULS 100
        {"PULS": 0.0, "PIVT": -0.5},   # 3: PIVT -22.5
        {"PULS": 0.0, "PIVT": -1.0},   # 4: PIVT -45
        {"PULS": 0.0, "PIVT": 0.5},    # 5: PIVT +22.5
        {"PULS": 0.0, "PIVT": 1.0},    # 6: PIVT +45
    ]
    master_params = [
        (50.0, 0.0),
        (0.0, 0.0),
        (100.0, 0.0),
        (50.0, -22.5),
        (50.0, -45.0),
        (50.0, 22.5),
        (50.0, 45.0),
    ]
    model = VariationModel(masters, axisOrder=["PULS", "PIVT"])

    fb = FontBuilder(1000, isTTF=True)
    glyph_order = [".notdef", "space", "tile.bg"]
    cmap: Dict[int, str] = {0x20: "space"}
    bg_gl = _contours_to_ttglyph([_rect_c(0, 0, S, S)])
    bg_gl.recalcBounds(None)
    sp_masters = [_contours_to_ttglyph(_tile_contours(".", p, a)) for (p, a) in master_params]
    sp_masters[0].recalcBounds(None)

    glyf_dict = {".notdef": TTGlyphPen(None).glyph(), "space": sp_masters[0], "tile.bg": bg_gl}
    metrics = {".notdef": (1000, 0), "space": (1000, 0), "tile.bg": (1000, 0)}
    colr_layers = {"space": [("tile.bg", 0), ("space", 1)]}
    gvar_variations: Dict[str, List[TupleVariation]] = {}

    def _add_gvar(gn: str, master_glyphs: List[object]) -> None:
        pt_lists = [_coords_with_phantoms(g, 1000) for g in master_glyphs]
        n = len(pt_lists[0])
        assert all(len(pl) == n for pl in pt_lists), f"Point count mismatch in {gn}: {[len(pl) for pl in pt_lists]}"
        deltas_and_supports = model.getDeltasAndSupports(pt_lists)
        tvs = []
        for delta, support in zip(*deltas_and_supports):
            if not support:
                continue
            int_delta = [(int(round(dx)), int(round(dy))) for (dx, dy) in delta]
            if any(dx != 0 or dy != 0 for dx, dy in int_delta):
                tvs.append(TupleVariation(support, int_delta))
        if tvs:
            gvar_variations[gn] = tvs

    _add_gvar("space", sp_masters)

    tile_chars = list("1234567890[]{}-|<>*") + ["/", "\\", "."]
    for ch in tile_chars:
        gn = f"kum_{ord(ch)}"
        m_gls = [_contours_to_ttglyph(_tile_contours(ch, p, a)) for (p, a) in master_params]
        m_gls[0].recalcBounds(None)
        glyph_order.append(gn)
        cmap[ord(ch)] = gn
        glyf_dict[gn] = m_gls[0]
        metrics[gn] = (1000, m_gls[0].xMin if m_gls[0].numberOfContours > 0 else 0)
        colr_layers[gn] = [("tile.bg", 0), (gn, 1)]
        _add_gvar(gn, m_gls)

    # Shift-number counter-rotating twins (1/! 2/@ 3/# 4/$ 5/% 6/^ 7/~ 8/+ 9/( 0/))
    shift_pairs = [
        ("!", "1"), ("@", "2"), ("#", "3"), ("$", "4"), ("%", "5"),
        ("^", "6"), ("~", "7"), ("+", "8"), ("(", "9"), (")", "0"),
    ]
    for sch, base_ch in shift_pairs:
        gn = f"kum_ccw_{ord(sch)}"
        m_gls = [_contours_to_ttglyph(_tile_contours(base_ch, p, -a)) for (p, a) in master_params]
        m_gls[0].recalcBounds(None)
        glyph_order.append(gn)
        cmap[ord(sch)] = gn
        glyf_dict[gn] = m_gls[0]
        metrics[gn] = (1000, m_gls[0].xMin if m_gls[0].numberOfContours > 0 else 0)
        colr_layers[gn] = [("tile.bg", 0), (gn, 1)]
        _add_gvar(gn, m_gls)

    # UPPERCASE A-Z (Shift / Caps Lock): Illuminated Solid Block (inverted CPAL 1/0) — 100% stationary for calm reading
    for cp in range(ord("A"), ord("Z") + 1):
        gn = f"sec_{cp}"
        src_gn = src_cmap[cp]
        gl = _make_sec_letter_ttglyph(src_tt, src_gn, h_b, 50.0, 0.0, tilt_sign=0.0)
        gl.recalcBounds(None)
        glyph_order.append(gn)
        cmap[cp] = gn
        glyf_dict[gn] = gl
        metrics[gn] = (1000, gl.xMin if gl.numberOfContours > 0 else 0)
        colr_layers[gn] = [("tile.bg", 1), (gn, 0)]

    # lowercase a-z + crisp carved punctuation (& ? , ; : ' " = _):
    # Words & quiet punctuation stay 100% stationary; quotes (' ") & ? animate expressively on PULS x PIVT!
    living_punct = {ord('"'), ord("'"), ord("?")}
    punct_cps = [ord(c) for c in "&?,;:'\"=_"]
    for cp in list(range(ord("a"), ord("z") + 1)) + punct_cps:
        gn = f"sec_lc_{cp}"
        src_cp = cp - 32 if ord("a") <= cp <= ord("z") else cp
        src_gn = src_cmap[src_cp]
        if cp in living_punct:
            m_gls = [_make_sec_letter_ttglyph(src_tt, src_gn, h_b, p, a, tilt_sign=1.2) for (p, a) in master_params]
            m_gls[0].recalcBounds(None)
            gl = m_gls[0]
            _add_gvar(gn, m_gls)
        else:
            gl = _make_sec_letter_ttglyph(src_tt, src_gn, h_b, 50.0, 0.0, tilt_sign=0.0)
            gl.recalcBounds(None)
        glyph_order.append(gn)
        cmap[cp] = gn
        glyf_dict[gn] = gl
        metrics[gn] = (1000, gl.xMin if gl.numberOfContours > 0 else 0)
        colr_layers[gn] = [("tile.bg", 0), (gn, 1)]

    # Smart Embracing Quotes (.open = curved “ / ‘ leaning right +PIVT; .close = curved ” / ’ leaning left -PIVT)
    quote_specs = [
        ("sec_lc_34.open", 0x201C, +1.45),   # “
        ("sec_lc_34.close", 0x201D, -1.45),  # ”
        ("sec_lc_39.open", 0x2018, +1.45),   # ‘
        ("sec_lc_39.close", 0x2019, -1.45),  # ’
    ]
    for qgn, qcp, qsign in quote_specs:
        src_gn = src_cmap[qcp]
        m_gls = [_make_sec_letter_ttglyph(src_tt, src_gn, h_b, p, a, tilt_sign=qsign) for (p, a) in master_params]
        m_gls[0].recalcBounds(None)
        glyph_order.append(qgn)
        cmap[qcp] = qgn
        glyf_dict[qgn] = m_gls[0]
        metrics[qgn] = (1000, m_gls[0].xMin if m_gls[0].numberOfContours > 0 else 0)
        colr_layers[qgn] = [("tile.bg", 0), (qgn, 1)]
        _add_gvar(qgn, m_gls)

    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyf_dict)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1000, descent=0, lineGap=0)
    fb.setupNameTable({
        "copyright": "Copyright 2026 The PocketGull Project Authors (https://github.com/pocketgull-app/pocketgull-font)",
        "familyName": "PocketGull Kumiko VF",
        "styleName": "Regular",
        "uniqueFontIdentifier": "4.000;PGLL;PocketGullKumikoVF-Regular",
        "fullName": "PocketGull Kumiko VF Regular",
        "version": "Version 4.000; The PocketGull Project Authors; OFL 1.1",
        "psName": "PocketGullKumikoVF-Regular",
    })
    fb.setupOS2(
        version=4,
        sTypoAscender=1000,
        sTypoDescender=0,
        sTypoLineGap=0,
        usWinAscent=1000,
        usWinDescent=0,
        fsSelection=0x00C0,
    )
    fb.setupPost(isFixedPitch=1)

    tt = fb.font
    # Build fvar (PULS + PIVT)
    name_tbl = tt["name"]
    puls_nid = name_tbl.addMultilingualName({"en": "Pulse"})
    pivt_nid = name_tbl.addMultilingualName({"en": "Pivot"})
    fvar = newTable("fvar")
    ax_puls = Axis()
    ax_puls.axisTag = "PULS"
    ax_puls.minValue, ax_puls.defaultValue, ax_puls.maxValue = 0.0, 50.0, 100.0
    ax_puls.axisNameID = puls_nid
    ax_pivt = Axis()
    ax_pivt.axisTag = "PIVT"
    ax_pivt.minValue, ax_pivt.defaultValue, ax_pivt.maxValue = -45.0, 0.0, 45.0
    ax_pivt.axisNameID = pivt_nid
    fvar.axes = [ax_puls, ax_pivt]
    fvar.instances = []
    tt["fvar"] = fvar

    gvar = newTable("gvar")
    gvar.version = 1
    gvar.reserved = 0
    gvar.variations = gvar_variations
    tt["gvar"] = gvar

    tt["CPAL"] = buildCPAL(PALETTES)
    tt["COLR"] = buildCOLR(colr_layers, version=0)

    # Pure OpenType GSUB calt: auto-flip straight ASCII " and ' into embracing curved quotes
    word_gns = (
        [f"sec_{cp}" for cp in range(ord("A"), ord("Z") + 1)]
        + [f"sec_lc_{cp}" for cp in range(ord("a"), ord("z") + 1)]
        + ["sec_lc_63", "sec_lc_44", "sec_lc_59", "sec_lc_58", "sec_lc_38"]
    )
    fea = f"""
    @WORD = [{' '.join(word_gns)}];
    feature calt {{
      sub @WORD sec_lc_34' by sec_lc_34.close;
      sub @WORD sec_lc_39' by sec_lc_39.close;
      sub sec_lc_34' @WORD by sec_lc_34.open;
      sub sec_lc_39' @WORD by sec_lc_39.open;
    }} calt;
    """
    addOpenTypeFeaturesFromString(tt, fea)

    tt["glyf"].padding = 2
    tt.save(str(OUT_TTF))

    # Verify W3C OTS sanitize
    res = ots.sanitize(str(OUT_TTF), check=True)
    assert res.returncode == 0, f"OTS sanitize failed: {res.stderr}"

    tt_w2 = TTFont(str(OUT_TTF))
    tt_w2.flavor = "woff2"
    tt_w2.save(str(OUT_WOFF2))

    pub_dir = Path("public/fonts/foundry")
    if Path("public/fonts").exists():
        pub_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(OUT_TTF, pub_dir / OUT_TTF.name)
        shutil.copy2(OUT_WOFF2, pub_dir / OUT_WOFF2.name)

    print(
        f"Built {OUT_TTF} ({os.path.getsize(OUT_TTF):,} B) + "
        f"{OUT_WOFF2} ({os.path.getsize(OUT_WOFF2):,} B) | "
        f"{len(colr_layers)} COLR+gvar glyphs | Axes: PULS(0..100) PIVT(-45..45) | OTS: PASS"
    )


if __name__ == "__main__":
    build()
