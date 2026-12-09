#!/usr/bin/env python3
"""
PocketGull Astrolabe™ Kinetic VF — 3-Color Brass Orrery & Celestial COLR/CPAL
==============================================================================
Fixed-pitch 1000x1000 UPM variable COLR/CPAL keyboard instrument (PULS + PIVT):
  - A-Z, a-z, &       -> Engraved celestial capital tiles (accent color 2)
  - 1..0 (number row) -> 10 Horological & Celestial Motifs:
      1 Astrolabe Rete · 2 Compass Rose · 3 Solar Burst · 4 Orrery Gear
      5 Lunar Orbit    · 6 Armillary    · 7 Alidade     · 8 Octagram Star
      9 Meridian Grid  · 0 Horizon Grid
  - [ ] { } - | < > * / \ . -> Engraved brass rails, mitered corners & rivets
  - Axis PULS (0..50..100): Fine cartographic etching -> bold Art Deco relief
  - Axis PIVT (-45..0..+45): Counter-rotating astrolabe rings, gears & compasses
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
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables._f_v_a_r import Axis, NamedInstance
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.ttLib.tables._g_v_a_r import TupleVariation
from fontTools.varLib.builder import buildVarIdxMap, buildVarStore
from fontTools.varLib.models import VariationModel

SRC_LATIN = Path("fonts/ttf/PocketGull-Slab-Bold.ttf")
OUT_TTF = Path("fonts/foundry/PocketGull-Astrolabe-VF.ttf")
OUT_WOFF2 = Path("fonts/foundry/PocketGull-Astrolabe-VF.woff2")

S = 1000.0
M = 500.0
Contour = List[Tuple[float, float]]


def _hex(h: str) -> Tuple[float, float, float, float]:
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, 1.0)


# (0 = Celestial Ground, 1 = Engraved Brass/Copper, 2 = Starlight/Turquoise/Amber Accent)
PALETTES = [
    [_hex("#0B1426"), _hex("#D9B253"), _hex("#F7F1E1")],  # 0: Midnight Observatory & Brass
    [_hex("#F5EFE2"), _hex("#8C4B24"), _hex("#1B3A5C")],  # 1: Greenwich Parchment & Copper
    [_hex("#102B4E"), _hex("#E8C05A"), _hex("#5EEAD4")],  # 2: Persian Lapis & 24k Gold
    [_hex("#121214"), _hex("#CBD5E1"), _hex("#F59E0B")],  # 3: Obsidian & Lunar Silver
]


def _rot(pt: Tuple[float, float], deg: float, cx: float = M, cy: float = M) -> Tuple[float, float]:
    if deg == 0.0:
        return pt
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    dx, dy = pt[0] - cx, pt[1] - cy
    return (cx + dx * c - dy * s, cy + dx * s + dy * c)


def _rect_c(x0: float, y0: float, x1: float, y1: float, deg: float = 0.0) -> Contour:
    return [_rot(p, deg) for p in ((x0, y0), (x0, y1), (x1, y1), (x1, y0))]


def _bar_c(p0: Tuple[float, float], p1: Tuple[float, float], w: float, deg: float = 0.0) -> Contour:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * (w * 0.5), dx / ln * (w * 0.5)
    pts = [(p0[0] - nx, p0[1] - ny), (p0[0] + nx, p0[1] + ny), (p1[0] + nx, p1[1] + ny), (p1[0] - nx, p1[1] - ny)]
    return [_rot(p, deg) for p in pts]


def _disc_c(cx: float, cy: float, r: float, steps: int = 20, deg: float = 0.0) -> Contour:
    return [_rot((cx + r * math.cos(-2 * math.pi * i / steps), cy + r * math.sin(-2 * math.pi * i / steps)), deg) for i in range(steps)]


def _ring_c(cx: float, cy: float, r: float, w: float, steps: int = 24, deg: float = 0.0) -> List[Contour]:
    ro = r + w * 0.5
    ri = max(8.0, r - w * 0.5)
    outer = [_rot((cx + ro * math.cos(-2 * math.pi * i / steps), cy + ro * math.sin(-2 * math.pi * i / steps)), deg) for i in range(steps)]
    inner = [_rot((cx + ri * math.cos(2 * math.pi * i / steps), cy + ri * math.sin(2 * math.pi * i / steps)), deg) for i in range(steps)]
    return [outer, inner]


def _star_c(cx: float, cy: float, r_out: float, r_in: float, points: int, deg: float = 0.0) -> Contour:
    pts = []
    for i in range(points * 2):
        a = -math.pi * i / points
        r = r_out if i % 2 == 0 else r_in
        pts.append(_rot((cx + r * math.cos(a), cy + r * math.sin(a)), deg))
    return pts


def _seam_c(puls: float) -> List[Contour]:
    h = 18.0 + 22.0 * (puls / 100.0)
    return [_rect_c(0, 0, S, h), _rect_c(0, S - h, S, S), _rect_c(0, 0, h, S), _rect_c(S - h, 0, S, S)]


def _astrolabe_layers(ch: str, puls: float, pivt: float) -> Tuple[List[Contour], List[Contour]]:
    """Return (brass_layer_contours, accent_layer_contours) with strictly fixed topology."""
    w = 14.0 + 48.0 * (puls / 100.0)  # 14..38..62 UPM
    ws = w * 0.72
    rw = 28.0 + 30.0 * (puls / 100.0)
    rb = 14.0 + 16.0 * (puls / 100.0)
    rv = 26.0 + 20.0 * (puls / 100.0)  # rivet diamond radius

    if ch == "1":  # Astrolabe Rete (concentric brass ring + offset ecliptic ring + crosshairs)
        brass = _seam_c(puls) + _ring_c(M, M, 370.0, w, 28, pivt) + [
            _bar_c((M - 370, M), (M + 370, M), ws * 0.7, pivt),
            _bar_c((M, M - 370), (M, M + 370), ws * 0.7, pivt),
        ]
        accent = _ring_c(M, M + 95.0, 215.0, ws, 24, -pivt * 1.2) + [_disc_c(M, M, 32.0 + 24.0 * (puls / 100.0), 16)]
        return brass, accent

    if ch == "2":  # Compass Rose (outer bezel + 8-point cardinal star)
        brass = _seam_c(puls) + _ring_c(M, M, 375.0, w * 0.8, 24, 0.0) + [
            _star_c(M, M, 340.0, 70.0 + 55.0 * (puls / 100.0), 4, pivt + 45.0),
        ]
        accent = [_star_c(M, M, 365.0, 62.0 + 50.0 * (puls / 100.0), 4, pivt)]
        return brass, accent

    if ch == "3":  # Solar Burst (12 rotating rays + radiant core)
        brass = _seam_c(puls) + [
            _bar_c((M + 145 * math.cos(k * math.pi / 6), M + 145 * math.sin(k * math.pi / 6)),
                   (M + 375 * math.cos(k * math.pi / 6), M + 375 * math.sin(k * math.pi / 6)), ws * 0.85, pivt)
            for k in range(12)
        ]
        accent = _ring_c(M, M, 140.0, w * 0.85, 20, -pivt) + [_disc_c(M, M, 55.0 + 35.0 * (puls / 100.0), 16)]
        return brass, accent

    if ch == "4":  # Orrery Escapement Gear (12 teeth + spoked wheel)
        brass = _seam_c(puls) + _ring_c(M, M, 280.0, w, 24, pivt) + [
            _bar_c((M + 280 * math.cos(k * math.pi / 6), M + 280 * math.sin(k * math.pi / 6)),
                   (M + 380 * math.cos(k * math.pi / 6), M + 380 * math.sin(k * math.pi / 6)), w * 1.05, pivt)
            for k in range(12)
        ]
        accent = [
            _bar_c((M - 260, M), (M + 260, M), ws * 0.8, pivt),
            _bar_c((M, M - 260), (M, M + 260), ws * 0.8, pivt),
            _disc_c(M, M, 75.0 + 30.0 * (puls / 100.0), 16),
        ]
        return brass, accent

    if ch == "5":  # Lunar Orbit (orbital ring + twin opposing moons)
        brass = _seam_c(puls) + _ring_c(M, M, 340.0, ws, 28, pivt) + _ring_c(M, M, 165.0, ws * 0.8, 20, -pivt)
        r_m = 46.0 + 34.0 * (puls / 100.0)
        accent = [
            _disc_c(M + 340 * math.cos(math.radians(pivt)), M + 340 * math.sin(math.radians(pivt)), r_m, 16),
            _disc_c(M - 340 * math.cos(math.radians(pivt)), M - 340 * math.sin(math.radians(pivt)), r_m * 0.72, 16),
            _disc_c(M, M, r_m * 0.85, 16),
        ]
        return brass, accent

    if ch == "6":  # Armillary Sphere (outer sphere + tilted equatorial ellipses)
        brass = _seam_c(puls) + _ring_c(M, M, 370.0, w * 0.85, 28, 0.0)
        # Fixed-topology 24-pt ellipse ring for ecliptic band
        steps = 24
        accent = []
        for tilt in (pivt, pivt + 90.0):
            outer = [_rot((M + 355 * math.cos(-2 * math.pi * i / steps), M + 145 * math.sin(-2 * math.pi * i / steps)), tilt) for i in range(steps)]
            inner = [_rot((M + (355 - ws) * math.cos(2 * math.pi * i / steps), M + max(20, 145 - ws) * math.sin(2 * math.pi * i / steps)), tilt) for i in range(steps)]
            accent.extend([outer, inner])
        return brass, accent

    if ch == "7":  # Alidade Pointer (graduated bezel + swinging sight rule)
        brass = _seam_c(puls) + _ring_c(M, M, 355.0, w * 0.8, 24, 0.0) + [
            _bar_c((M + 310 * math.cos(k * math.pi / 4), M + 310 * math.sin(k * math.pi / 4)),
                   (M + 380 * math.cos(k * math.pi / 4), M + 380 * math.sin(k * math.pi / 4)), ws * 0.8, 0.0)
            for k in range(8)
        ]
        accent = [
            _bar_c((M - 365, M), (M + 365, M), w * 0.9, pivt),
            _star_c(M, M, 105.0 + 35.0 * (puls / 100.0), 42.0, 4, pivt),
        ]
        return brass, accent

    if ch == "8":  # Persian Octagram Star (two counter-rotating squares)
        r = 350.0
        sq1 = [(M - r * 0.72, M - r * 0.72), (M + r * 0.72, M - r * 0.72), (M + r * 0.72, M + r * 0.72), (M - r * 0.72, M + r * 0.72)]
        brass = _seam_c(puls) + [_bar_c(sq1[i], sq1[(i + 1) % 4], w, pivt) for i in range(4)]
        accent = [_bar_c(sq1[i], sq1[(i + 1) % 4], ws, -pivt + 45.0) for i in range(4)] + [_disc_c(M, M, 48.0 + 28.0 * (puls / 100.0), 16)]
        return brass, accent

    if ch == "9":  # Meridian Grid
        brass = _seam_c(puls) + [_bar_c((x, 120), (x, 880), ws, 0.0) for x in (220, 500, 780)]
        accent = _ring_c(M, M, 175.0, ws, 20, pivt) + [_bar_c((140, M), (860, M), ws * 0.75, pivt * 0.5)]
        return brass, accent

    if ch == "0":  # Horizon Grid
        brass = _seam_c(puls) + [_bar_c((120, y), (880, y), ws, 0.0) for y in (220, 500, 780)]
        accent = _ring_c(M, M, 175.0, ws, 20, -pivt) + [_bar_c((M, 140), (M, 860), ws * 0.75, pivt * 0.5)]
        return brass, accent

    # Brass Frame Corners & Rails (with accent rivets in color 2!)
    rivet = [_star_c(M, M, rv * 1.8, rv * 0.7, 4, pivt)]
    if ch == "[":
        brass = [
            _rect_c(185 - rb, 0, 185 + rb, 815 + rb), _rect_c(185 - rb, 815 - rb, S, 815 + rb),
            _rect_c(M - rw, 0, M + rw, M + rw), _rect_c(M - rw, M - rw, S, M + rw),
            _rect_c(815 - rb, 0, 815 + rb, 185 + rb), _rect_c(815 - rb, 185 - rb, S, 185 + rb),
        ]
        return brass, rivet
    if ch == "]":
        brass = [
            _rect_c(815 - rb, 0, 815 + rb, 815 + rb), _rect_c(0, 815 - rb, 815 + rb, 815 + rb),
            _rect_c(M - rw, 0, M + rw, M + rw), _rect_c(0, M - rw, M + rw, M + rw),
            _rect_c(185 - rb, 0, 185 + rb, 185 + rb), _rect_c(0, 185 - rb, 185 + rb, 185 + rb),
        ]
        return brass, rivet
    if ch == "{":
        brass = [
            _rect_c(185 - rb, 185 - rb, 185 + rb, S), _rect_c(185 - rb, 185 - rb, S, 185 + rb),
            _rect_c(M - rw, M - rw, M + rw, S), _rect_c(M - rw, M - rw, S, M + rw),
            _rect_c(815 - rb, 815 - rb, 815 + rb, S), _rect_c(815 - rb, 815 - rb, S, 815 + rb),
        ]
        return brass, rivet
    if ch == "}":
        brass = [
            _rect_c(815 - rb, 185 - rb, 815 + rb, S), _rect_c(0, 185 - rb, 815 + rb, 185 + rb),
            _rect_c(M - rw, M - rw, M + rw, S), _rect_c(0, M - rw, M + rw, M + rw),
            _rect_c(185 - rb, 815 - rb, 185 + rb, S), _rect_c(0, 815 - rb, 185 + rb, 815 + rb),
        ]
        return brass, rivet
    if ch == "-":
        return [_rect_c(0, M - rw, S, M + rw), _rect_c(0, 185 - rb, S, 185 + rb), _rect_c(0, 815 - rb, S, 815 + rb)], [_disc_c(M, M, rv, 12)]
    if ch == "|":
        return [_rect_c(M - rw, 0, M + rw, S), _rect_c(185 - rb, 0, 185 + rb, S), _rect_c(815 - rb, 0, 815 + rb, S)], [_disc_c(M, M, rv, 12)]
    if ch == "*":
        return _seam_c(puls) + _ring_c(M, M, 340.0, w, 24, pivt), [_star_c(M, M, 280.0, 95.0, 8, -pivt)]
    if ch == "<":
        return [_rect_c(185 - rb, 185 - rb, 185 + rb * 1.4, 815 + rb), _rect_c(185 - rb, M - rw, S, M + rw), _rect_c(185 - rb, 185 - rb, S, 185 + rb), _rect_c(185 - rb, 815 - rb, S, 815 + rb)], rivet
    if ch == ">":
        return [_rect_c(815 - rb * 1.4, 185 - rb, 815 + rb, 815 + rb), _rect_c(0, M - rw, 815 + rb, M + rw), _rect_c(0, 185 - rb, 815 + rb, 185 + rb), _rect_c(0, 815 - rb, 815 + rb, 815 + rb)], rivet
    if ch == "/":
        return _seam_c(puls) + [_bar_c((120, 120), (880, 880), w, pivt)], [_disc_c(M, M, rv, 12)]
    if ch == "\\":
        return _seam_c(puls) + [_bar_c((120, 880), (880, 120), w, pivt)], [_disc_c(M, M, rv, 12)]
    return _seam_c(puls), []


def _contours_to_ttglyph(contours: List[Contour]):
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
    return GlyphCoordinates(pts + [(0, 0), (adv, 0), (0, 1000), (0, 0)])


def _make_letter_accent_glyph(
    src_tt: TTFont,
    gname: str,
    h_b: Tuple[float, float, float, float],
    puls: float,
    pivt: float,
    tilt_sign: float = 1.0,
):
    src_gl = src_tt["glyf"][gname]
    if src_gl.isComposite():
        pen = TTGlyphPen(src_tt.getGlyphSet())
        src_tt.getGlyphSet()[gname].draw(pen)
        src_gl = pen.glyph()
    src_gl.recalcBounds(src_tt["glyf"])

    base_sc = 520.0 / max(h_b[3] - h_b[1], 1.0)
    sc = base_sc * (0.85 + 0.28 * (puls / 100.0))
    cx0 = (src_gl.xMin + src_gl.xMax) * 0.5
    cy0 = (h_b[1] + h_b[3]) * 0.5
    dx, dy = M - cx0 * sc, M - cy0 * sc
    l_deg = pivt * 0.22 * tilt_sign  # gentle ±10 deg horological tilt (CW upper, CCW lower)

    coords = [tuple(round(v) for v in _rot((x * sc + dx, y * sc + dy), l_deg)) for (x, y) in src_gl.coordinates]
    raw_flags = [f & 0x3F for f in src_gl.flags]
    end_pts = list(src_gl.endPtsOfContours)

    # Deduplicate consecutive identical integer nodes on stationary glyphs (0 duplicate points)
    if tilt_sign == 0.0 and len(end_pts) > 0:
        clean_coords: List[Tuple[int, int]] = []
        clean_flags: List[int] = []
        clean_ends: List[int] = []
        start = 0
        for end in end_pts:
            c_pts = coords[start : end + 1]
            c_fl = raw_flags[start : end + 1]
            dedup_pts: List[Tuple[int, int]] = []
            dedup_fl: List[int] = []
            for pt, fl in zip(c_pts, c_fl):
                if dedup_pts and dedup_pts[-1] == pt:
                    if fl & 0x01:
                        dedup_fl[-1] |= 0x01
                    continue
                dedup_pts.append(pt)
                dedup_fl.append(fl)
            while len(dedup_pts) > 2 and dedup_pts[0] == dedup_pts[-1]:
                if dedup_fl[-1] & 0x01:
                    dedup_fl[0] |= 0x01
                dedup_pts.pop()
                dedup_fl.pop()
            if len(dedup_pts) >= 3:
                clean_coords.extend(dedup_pts)
                clean_flags.extend(dedup_fl)
                clean_ends.append(len(clean_coords) - 1)
            start = end + 1
        coords, raw_flags, end_pts = clean_coords, clean_flags, clean_ends

    gl = TTGlyphPen(None).glyph()
    gl.numberOfContours = len(end_pts)
    gl.coordinates = GlyphCoordinates(coords)
    gl.flags = array.array("B", raw_flags)
    gl.endPtsOfContours = end_pts
    if hasattr(gl, "program"):
        gl.program.fromBytecode(b"")
    return gl


def _build_hvar_table(tt: TTFont) -> None:
    """Emit OpenType 1.8 HVAR table for zero-delta fixed-pitch 1000 UPM Astrolabe tiles."""
    hvar = newTable("HVAR")
    hvar.table = ot.HVAR()
    hvar.table.Version = 0x00010000
    fvar_axes = tt["fvar"].axes
    region_list = ot.VarRegionList()
    region_list.RegionAxisCount = len(fvar_axes)
    region_list.Region = []
    var_data = ot.VarData()
    var_data.Item = []
    var_data.VarRegionIndex = []
    var_data.NumShorts = 0
    store = buildVarStore(region_list, [var_data])
    hvar.table.VarStore = store
    hvar.table.AdvWidthMap = None
    hvar.table.LsbMap = None
    hvar.table.RsbMap = None
    tt["HVAR"] = hvar


def _build_base_table(tt: TTFont) -> None:
    """Emit OpenType BASE v1.0 cross-script baseline metrics table."""
    base = newTable("BASE")
    base.table = ot.BASE()
    base.table.Version = 0x00010000
    horiz = ot.Axis()
    btl = ot.BaseTagList()
    btl.BaselineTag = ["ideo", "romn"]
    horiz.BaseTagList = btl
    bsl = ot.BaseScriptList()
    rec = ot.BaseScriptRecord()
    rec.BaseScriptTag = "latn"
    rec.BaseScript = ot.BaseScript()
    rec.BaseScript.BaseLangSysRecord = []
    rec.BaseScript.DefaultMinMax = None
    bv = ot.BaseValues()
    bv.DefaultIndex = 1
    c_ideo = ot.BaseCoord()
    c_ideo.Format = 1
    c_ideo.Coordinate = 0
    c_romn = ot.BaseCoord()
    c_romn.Format = 1
    c_romn.Coordinate = 0
    bv.BaseCoord = [c_ideo, c_romn]
    rec.BaseScript.BaseValues = bv
    bsl.BaseScriptRecord = [rec]
    horiz.BaseScriptList = bsl
    base.table.HorizAxis = horiz
    base.table.VertAxis = None
    tt["BASE"] = base


def build() -> None:
    OUT_TTF.parent.mkdir(parents=True, exist_ok=True)
    src_tt = TTFont(str(SRC_LATIN))
    src_cmap = src_tt.getBestCmap()
    h_gl = src_tt["glyf"][src_cmap[ord("H")]]
    h_gl.recalcBounds(src_tt["glyf"])
    h_b = (float(h_gl.xMin), float(h_gl.yMin), float(h_gl.xMax), float(h_gl.yMax))

    masters = [
        {"PULS": 0.0, "PIVT": 0.0},
        {"PULS": -1.0, "PIVT": 0.0},
        {"PULS": 1.0, "PIVT": 0.0},
        {"PULS": 0.0, "PIVT": -0.5},
        {"PULS": 0.0, "PIVT": -1.0},
        {"PULS": 0.0, "PIVT": 0.5},
        {"PULS": 0.0, "PIVT": 1.0},
    ]
    master_params = [(50.0, 0.0), (0.0, 0.0), (100.0, 0.0), (50.0, -22.5), (50.0, -45.0), (50.0, 22.5), (50.0, 45.0)]
    model = VariationModel(masters, axisOrder=["PULS", "PIVT"])

    fb = FontBuilder(1000, isTTF=True)
    glyph_order = [".notdef", "space", "tile.bg", "letter.frame"]
    cmap: Dict[int, str] = {0x20: "space"}
    bg_gl = _contours_to_ttglyph([_rect_c(0, 0, S, S)])
    bg_gl.recalcBounds(None)
    sp_masters = [_contours_to_ttglyph(_seam_c(p)) for (p, _) in master_params]
    sp_masters[0].recalcBounds(None)

    def _lframe(p: float) -> List[Contour]:
        h = 18.0 + 22.0 * (p / 100.0)
        b = 20.0 + 18.0 * (p / 100.0)
        return _seam_c(p) + [
            _rect_c(h + 26, h + 26, h + 26 + b, h + 26 + b),
            _rect_c(S - h - 26 - b, h + 26, S - h - 26, h + 26 + b),
            _rect_c(h + 26, S - h - 26 - b, h + 26 + b, S - h - 26),
            _rect_c(S - h - 26 - b, S - h - 26 - b, S - h - 26, S - h - 26),
        ]

    lf_masters = [_contours_to_ttglyph(_lframe(p)) for (p, _) in master_params]
    lf_masters[0].recalcBounds(None)

    glyf_dict = {
        ".notdef": TTGlyphPen(None).glyph(),
        "space": sp_masters[0],
        "tile.bg": bg_gl,
        "letter.frame": lf_masters[0],
    }
    metrics = {".notdef": (1000, 0), "space": (1000, 0), "tile.bg": (1000, 0), "letter.frame": (1000, 0)}
    colr_layers: Dict[str, List[Tuple[str, int]]] = {"space": [("tile.bg", 0), ("space", 1)]}
    gvar_variations: Dict[str, List[TupleVariation]] = {}

    def _add_gvar(gn: str, m_gls: List[object]) -> None:
        pt_lists = [_coords_with_phantoms(g, 1000) for g in m_gls]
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
    _add_gvar("letter.frame", lf_masters)

    tile_chars = list("1234567890[]{}-|<>*") + ["/", "\\", "."]
    for ch in tile_chars:
        gn = f"ast_{ord(ch)}"
        agn = f"ast_{ord(ch)}.acc"
        b_gls, a_gls = [], []
        for p, a in master_params:
            bc, ac = _astrolabe_layers(ch, p, a)
            b_gls.append(_contours_to_ttglyph(bc))
            a_gls.append(_contours_to_ttglyph(ac))
        b_gls[0].recalcBounds(None)
        glyph_order.append(gn)
        cmap[ord(ch)] = gn
        glyf_dict[gn] = b_gls[0]
        metrics[gn] = (1000, b_gls[0].xMin if b_gls[0].numberOfContours > 0 else 0)
        _add_gvar(gn, b_gls)

        layers = [("tile.bg", 0), (gn, 1)]
        if a_gls[0].numberOfContours > 0:
            a_gls[0].recalcBounds(None)
            glyph_order.append(agn)
            glyf_dict[agn] = a_gls[0]
            metrics[agn] = (1000, a_gls[0].xMin)
            _add_gvar(agn, a_gls)
            layers.append((agn, 2))
        colr_layers[gn] = layers

    # Shift-number counter-rotating gear & celestial twins (1/! 2/@ 3/# 4/$ 5/% 6/^ 7/~ 8/+ 9/( 0/))
    shift_pairs = [
        ("!", "1"), ("@", "2"), ("#", "3"), ("$", "4"), ("%", "5"),
        ("^", "6"), ("~", "7"), ("+", "8"), ("(", "9"), (")", "0"),
    ]
    for sch, base_ch in shift_pairs:
        gn = f"ast_ccw_{ord(sch)}"
        agn = f"ast_ccw_{ord(sch)}.acc"
        b_gls, a_gls = [], []
        for p, a in master_params:
            bc, ac = _astrolabe_layers(base_ch, p, -a)
            b_gls.append(_contours_to_ttglyph(bc))
            a_gls.append(_contours_to_ttglyph(ac))
        b_gls[0].recalcBounds(None)
        glyph_order.append(gn)
        cmap[ord(sch)] = gn
        glyf_dict[gn] = b_gls[0]
        metrics[gn] = (1000, b_gls[0].xMin if b_gls[0].numberOfContours > 0 else 0)
        _add_gvar(gn, b_gls)

        layers = [("tile.bg", 0), (gn, 1)]
        if a_gls[0].numberOfContours > 0:
            a_gls[0].recalcBounds(None)
            glyph_order.append(agn)
            glyf_dict[agn] = a_gls[0]
            metrics[agn] = (1000, a_gls[0].xMin)
            _add_gvar(agn, a_gls)
            layers.append((agn, 2))
        colr_layers[gn] = layers

    # UPPERCASE A-Z (Shift / Caps Lock): Solid Brass Medallion (bg=1, frame=0, letter=0) — 100% stationary for calm reading
    for cp in range(ord("A"), ord("Z") + 1):
        gn = f"cel_{cp}"
        src_gn = src_cmap[cp]
        gl = _make_letter_accent_glyph(src_tt, src_gn, h_b, 50.0, 0.0, tilt_sign=0.0)
        gl.recalcBounds(None)
        glyph_order.append(gn)
        cmap[cp] = gn
        glyf_dict[gn] = gl
        metrics[gn] = (1000, gl.xMin if gl.numberOfContours > 0 else 0)
        colr_layers[gn] = [("tile.bg", 1), ("letter.frame", 0), (gn, 0)]

    # lowercase a-z + crisp carved punctuation (& ? , ; : ' " = _):
    # Words & quiet punctuation stay 100% stationary; quotes (' ") & ? animate expressively on PULS x PIVT!
    living_punct = {ord('"'), ord("'"), ord("?")}
    punct_cps = [ord(c) for c in "&?,;:'\"=_"]
    for cp in list(range(ord("a"), ord("z") + 1)) + punct_cps:
        gn = f"cel_lc_{cp}"
        src_cp = cp - 32 if ord("a") <= cp <= ord("z") else cp
        src_gn = src_cmap[src_cp]
        if cp in living_punct:
            m_gls = [_make_letter_accent_glyph(src_tt, src_gn, h_b, p, a, tilt_sign=1.45) for (p, a) in master_params]
            m_gls[0].recalcBounds(None)
            gl = m_gls[0]
            _add_gvar(gn, m_gls)
        else:
            gl = _make_letter_accent_glyph(src_tt, src_gn, h_b, 50.0, 0.0, tilt_sign=0.0)
            gl.recalcBounds(None)
        glyph_order.append(gn)
        cmap[cp] = gn
        glyf_dict[gn] = gl
        metrics[gn] = (1000, gl.xMin if gl.numberOfContours > 0 else 0)
        colr_layers[gn] = [("tile.bg", 0), ("letter.frame", 1), (gn, 2)]

    # Smart Embracing Quotes (.open = curved “ / ‘ leaning right +PIVT; .close = curved ” / ’ leaning left -PIVT)
    quote_specs = [
        ("cel_lc_34.open", 0x201C, +1.55),   # “
        ("cel_lc_34.close", 0x201D, -1.55),  # ”
        ("cel_lc_39.open", 0x2018, +1.55),   # ‘
        ("cel_lc_39.close", 0x2019, -1.55),  # ’
    ]
    for qgn, qcp, qsign in quote_specs:
        src_gn = src_cmap[qcp]
        m_gls = [_make_letter_accent_glyph(src_tt, src_gn, h_b, p, a, tilt_sign=qsign) for (p, a) in master_params]
        m_gls[0].recalcBounds(None)
        glyph_order.append(qgn)
        cmap[qcp] = qgn
        glyf_dict[qgn] = m_gls[0]
        metrics[qgn] = (1000, m_gls[0].xMin if m_gls[0].numberOfContours > 0 else 0)
        colr_layers[qgn] = [("tile.bg", 0), ("letter.frame", 1), (qgn, 2)]
        _add_gvar(qgn, m_gls)

    # Full 256 Unicode Braille Patterns (U+2800..U+28FF) for tactile/clinical accessibility parity
    for bcp in range(0x2800, 0x2900):
        src_bgn = src_cmap.get(bcp)
        if not src_bgn:
            continue
        bgn = f"braille_{bcp:04X}"
        src_bgl = src_tt["glyf"][src_bgn]
        if src_bgl.numberOfContours > 0:
            bgl = _make_letter_accent_glyph(src_tt, src_bgn, h_b, 50.0, 0.0, tilt_sign=0.0)
            bgl.recalcBounds(None)
            lsb = bgl.xMin if bgl.numberOfContours > 0 else 0
        else:
            bgl = TTGlyphPen(None).glyph()
            lsb = 0
        glyph_order.append(bgn)
        cmap[bcp] = bgn
        glyf_dict[bgn] = bgl
        metrics[bgn] = (1000, lsb)

    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyf_dict)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1000, descent=0, lineGap=0)
    fb.setupNameTable({
        "copyright": "Copyright 2026 The PocketGull Project Authors (https://github.com/pocketgull-app/pocketgull-font)",
        "familyName": "PocketGull Astrolabe VF",
        "styleName": "Regular",
        "uniqueFontIdentifier": "4.000;PGLL;PocketGullAstrolabeVF-Regular",
        "fullName": "PocketGull Astrolabe VF Regular",
        "version": "Version 4.000; The PocketGull Project Authors; OFL 1.1",
        "psName": "PocketGullAstrolabeVF-Regular",
    })
    fb.setupOS2(
        version=4,
        fsType=0x0000,
        achVendID="PGLL",
        sTypoAscender=1000,
        sTypoDescender=0,
        sTypoLineGap=0,
        usWinAscent=1000,
        usWinDescent=0,
        sxHeight=520,
        sCapHeight=720,
        fsSelection=0x00C0,
    )
    fb.setupPost(isFixedPitch=1)

    tt = fb.font
    tt["head"].fontRevision = 4.000

    name_tbl = tt["name"]
    puls_nid = name_tbl.addMultilingualName({"en": "Pulse"})
    pivt_nid = name_tbl.addMultilingualName({"en": "Pivot"})
    inst_quiet_nid = name_tbl.addMultilingualName({"en": "Quiet Orrery"})
    inst_bal_nid = name_tbl.addMultilingualName({"en": "Regular"})
    inst_res_nid = name_tbl.addMultilingualName({"en": "Resonant Forge"})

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

    insts = []
    for nid, coords_map in [
        (inst_quiet_nid, {"PULS": 15.0, "PIVT": -24.0}),
        (inst_bal_nid, {"PULS": 50.0, "PIVT": 0.0}),
        (inst_res_nid, {"PULS": 88.0, "PIVT": 28.0}),
    ]:
        ni = NamedInstance()
        ni.subfamilyNameID = nid
        ni.coordinates = coords_map
        insts.append(ni)
    fvar.instances = insts
    tt["fvar"] = fvar

    buildStatTable(
        tt,
        axes=[
            dict(
                tag="PULS",
                name="Pulse",
                ordering=0,
                values=[
                    dict(value=15.0, name="Quiet"),
                    dict(value=50.0, name="Regular", flags=0x2),
                    dict(value=88.0, name="Resonant"),
                ],
            ),
            dict(
                tag="PIVT",
                name="Pivot",
                ordering=1,
                values=[
                    dict(value=-24.0, name="Counter"),
                    dict(value=0.0, name="Balanced", flags=0x2),
                    dict(value=28.0, name="Forward"),
                ],
            ),
        ],
    )

    gvar = newTable("gvar")
    gvar.version = 1
    gvar.reserved = 0
    gvar.variations = gvar_variations
    tt["gvar"] = gvar

    _build_hvar_table(tt)

    tt["CPAL"] = buildCPAL(PALETTES)
    tt["COLR"] = buildCOLR(colr_layers, version=0)

    # Pure OpenType GSUB: calt smart quotes + tnum/zero/ss01 clinical/horological feature parity
    word_gns = (
        [f"cel_{cp}" for cp in range(ord("A"), ord("Z") + 1)]
        + [f"cel_lc_{cp}" for cp in range(ord("a"), ord("z") + 1)]
        + ["cel_lc_63", "cel_lc_44", "cel_lc_59", "cel_lc_58", "cel_lc_38"]
    )
    fea = f"""
    @WORD = [{' '.join(word_gns)}];
    feature calt {{
      sub @WORD cel_lc_34' by cel_lc_34.close;
      sub @WORD cel_lc_39' by cel_lc_39.close;
      sub cel_lc_34' @WORD by cel_lc_34.open;
      sub cel_lc_39' @WORD by cel_lc_39.open;
    }} calt;
    feature tnum {{
      sub ast_48 by ast_48;
    }} tnum;
    feature zero {{
      sub ast_48 by ast_ccw_41;
    }} zero;
    feature ss01 {{
      sub ast_49 by ast_ccw_33;
      sub ast_50 by ast_ccw_64;
      sub ast_51 by ast_ccw_35;
      sub ast_52 by ast_ccw_36;
    }} ss01;
    """
    addOpenTypeFeaturesFromString(tt, fea)

    # Build BASE v1.0 AFTER addOpenTypeFeaturesFromString so feaLib never overwrites it
    _build_base_table(tt)

    # Strip legacy Macintosh platformID==1 records from name table (Windows Unicode BMP only)
    tt["name"].names = [n for n in tt["name"].names if n.platformID != 1]

    tt["glyf"].padding = 2
    tt.save(str(OUT_TTF))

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
        f"{len(colr_layers)} 3-color COLR+gvar glyphs | Axes: PULS(0..100) PIVT(-45..45) | OTS: PASS"
    )


if __name__ == "__main__":
    build()
