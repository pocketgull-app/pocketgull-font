#!/usr/bin/env python3
"""
PocketGull Secession™ Kinetic VF — Variable COLR/CPAL (PULS + PIVT)
====================================================================
1897 Vienna Secession / Wiener Werkstätte carved figure-ground variable COLR font:
  - Axis PULS (0..50..100): Morphs the inner gold frame, corner jewel bosses,
    and letter scale from refined copperplate engraving to bold poster woodblock
    with zero text reflow (locked proportional tile advance widths).
  - Axis PIVT (-15..0..+15): Pivots each letter inside its stationary gold-lined
    tile frame like movable type on a brass pin.
  - 4 built-in CPAL palettes (Obsidian/Gold, Forest/Cream, Terracotta/Parchment, Cobalt/Brass).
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
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables._f_v_a_r import Axis
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.ttLib.tables._g_v_a_r import TupleVariation
from fontTools.varLib.models import VariationModel

SRC = Path("fonts/ttf/PocketGull-Slab-Bold.ttf")
OUT_TTF = Path("fonts/foundry/PocketGull-Secession-VF.ttf")
OUT_WOFF2 = Path("fonts/foundry/PocketGull-Secession-VF.woff2")

TILE_Y0 = -40.0
TILE_Y1 = 780.0
WAIST_Y = 370.0
GAP = 30
INS = 24.0


def _hex(h: str) -> Tuple[float, float, float, float]:
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, 1.0)


PALETTES = [
    [_hex("#181614"), _hex("#D8B252")],  # 0: Obsidian & 24k Gold
    [_hex("#193B2D"), _hex("#F4EDE0")],  # 1: Wiener Forest & Cream
    [_hex("#7C2D23"), _hex("#F7EFE2")],  # 2: Terracotta & Parchment
    [_hex("#1A2E4C"), _hex("#E2BC64")],  # 3: Secession Cobalt & Brass
]


def _rot(pt: Tuple[float, float], deg: float, cx: float, cy: float) -> Tuple[float, float]:
    if deg == 0.0:
        return pt
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    dx, dy = pt[0] - cx, pt[1] - cy
    return (cx + dx * c - dy * s, cy + dx * s + dy * c)


def _rect_c(x0: float, y0: float, x1: float, y1: float) -> List[Tuple[float, float]]:
    return [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]


def _coords_with_phantoms(gl, adv: int) -> GlyphCoordinates:
    pts = [(int(x), int(y)) for (x, y) in gl.coordinates] if gl.numberOfContours > 0 else []
    return GlyphCoordinates(pts + [(0, 0), (adv, 0), (0, 820), (0, -180)])


def _extract_flat_glyph(src_tt: TTFont, gname: str):
    gl = src_tt["glyf"][gname]
    if gl.isComposite():
        pen = TTGlyphPen(src_tt.getGlyphSet())
        src_tt.getGlyphSet()[gname].draw(pen)
        gl = pen.glyph()
    gl.recalcBounds(src_tt["glyf"])
    return gl


def _make_secession_glyph(src_gl, h_b: Tuple[float, float, float, float], tile_w: int, puls: float, pivt: float):
    base_sc = 485.0 / max(h_b[3] - h_b[1], 1.0)
    sc = base_sc * (0.82 + 0.33 * (puls / 100.0))  # 0.82x .. 0.985x .. 1.15x
    cx_tile = tile_w * 0.5
    cx0 = (src_gl.xMin + src_gl.xMax) * 0.5
    cy0 = (h_b[1] + h_b[3]) * 0.5
    dx = cx_tile - cx0 * sc
    dy = WAIST_Y - cy0 * sc

    all_coords: List[Tuple[int, int]] = []
    all_flags: List[int] = []
    all_ends: List[int] = []

    for x, y in src_gl.coordinates:
        tx, ty = x * sc + dx, y * sc + dy
        rx, ry = _rot((tx, ty), pivt, cx_tile, WAIST_Y)
        all_coords.append((round(rx), round(ry)))
    all_flags.extend(f & 0x3F for f in src_gl.flags)
    all_ends.extend(src_gl.endPtsOfContours)

    # Breathing frame, corner bosses, and waist miter notches (fixed 4-pt rects)
    fw = 10.0 + 24.0 * (puls / 100.0)     # 10..22..34 UPM
    cs = 18.0 + 30.0 * (puls / 100.0)     # 18..33..48 UPM
    nl = 16.0 + 28.0 * (puls / 100.0)     # 16..30..44 UPM
    nh = 10.0 + 16.0 * (puls / 100.0)     # 10..18..26 UPM

    rects = [
        _rect_c(INS, TILE_Y0 + INS, tile_w - INS, TILE_Y0 + INS + fw),
        _rect_c(INS, TILE_Y1 - INS - fw, tile_w - INS, TILE_Y1 - INS),
        _rect_c(INS, TILE_Y0 + INS, INS + fw, TILE_Y1 - INS),
        _rect_c(tile_w - INS - fw, TILE_Y0 + INS, tile_w - INS, TILE_Y1 - INS),
        _rect_c(INS, TILE_Y0 + INS, INS + cs, TILE_Y0 + INS + cs),
        _rect_c(tile_w - INS - cs, TILE_Y0 + INS, tile_w - INS, TILE_Y0 + INS + cs),
        _rect_c(INS, TILE_Y1 - INS - cs, INS + cs, TILE_Y1 - INS),
        _rect_c(tile_w - INS - cs, TILE_Y1 - INS - cs, tile_w - INS, TILE_Y1 - INS),
        _rect_c(INS, WAIST_Y - nh * 0.5, INS + fw + nl, WAIST_Y + nh * 0.5),
        _rect_c(tile_w - INS - fw - nl, WAIST_Y - nh * 0.5, tile_w - INS, WAIST_Y + nh * 0.5),
    ]
    for r in rects:
        for pt in r:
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


def _make_bg_glyph(tile_w: int):
    pen = TTGlyphPen(None)
    pen.moveTo((0, round(TILE_Y0)))
    pen.lineTo((0, round(TILE_Y1)))
    pen.lineTo((tile_w, round(TILE_Y1)))
    pen.lineTo((tile_w, round(TILE_Y0)))
    pen.closePath()
    gl = pen.glyph()
    if hasattr(gl, "program"):
        gl.program.fromBytecode(b"")
    gl.recalcBounds(None)
    return gl


def build() -> None:
    OUT_TTF.parent.mkdir(parents=True, exist_ok=True)
    src_tt = TTFont(str(SRC))
    src_cmap = src_tt.getBestCmap()
    h_gl = _extract_flat_glyph(src_tt, src_cmap[ord("H")])
    h_b = (float(h_gl.xMin), float(h_gl.yMin), float(h_gl.xMax), float(h_gl.yMax))
    base_sc = 485.0 / max(h_b[3] - h_b[1], 1.0)

    masters = [
        {"PULS": 0.0, "PIVT": 0.0},
        {"PULS": -1.0, "PIVT": 0.0},
        {"PULS": 1.0, "PIVT": 0.0},
        {"PULS": 0.0, "PIVT": -1.0},
        {"PULS": 0.0, "PIVT": 1.0},
    ]
    master_params = [
        (50.0, 0.0),
        (0.0, 0.0),
        (100.0, 0.0),
        (50.0, -15.0),
        (50.0, 15.0),
    ]
    model = VariationModel(masters, axisOrder=["PULS", "PIVT"])

    fb = FontBuilder(1000, isTTF=True)
    glyph_order = [".notdef", "space"]
    cmap: Dict[int, str] = {0x20: "space"}
    glyf_dict = {".notdef": TTGlyphPen(None).glyph(), "space": TTGlyphPen(None).glyph()}
    metrics = {".notdef": (500, 0), "space": (280, 0)}
    colr_layers: Dict[str, List[Tuple[str, int]]] = {}
    gvar_variations: Dict[str, List[TupleVariation]] = {}

    tiled_cps = (
        list(range(ord("A"), ord("Z") + 1))
        + list(range(ord("0"), ord("9") + 1))
        + [ord("&"), ord("!"), ord("?"), ord("+"), ord("-"), ord("."), ord(":")]
    )

    for cp in tiled_cps:
        src_gn = src_cmap.get(cp)
        if not src_gn:
            continue
        src_gl = _extract_flat_glyph(src_tt, src_gn)
        if src_gl.numberOfContours <= 0:
            continue

        lw = max((src_gl.xMax - src_gl.xMin) * base_sc, 1.0)
        tile_w = max(int(round(lw + 240)), 390)
        adv = tile_w + GAP

        gn = f"sec_{cp}"
        bgn = f"sec_{cp}.bg"
        bg_gl = _make_bg_glyph(tile_w)
        m_gls = [_make_secession_glyph(src_gl, h_b, tile_w, p, a) for (p, a) in master_params]
        m_gls[0].recalcBounds(None)

        glyph_order.extend([gn, bgn])
        cmap[cp] = gn
        glyf_dict[gn] = m_gls[0]
        glyf_dict[bgn] = bg_gl
        metrics[gn] = (adv, m_gls[0].xMin if m_gls[0].numberOfContours > 0 else 0)
        metrics[bgn] = (adv, 0)
        colr_layers[gn] = [(bgn, 0), (gn, 1)]

        pt_lists = [_coords_with_phantoms(g, adv) for g in m_gls]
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

        # Lowercase a-z: Inverted Illuminated Companion (CPAL 1/0) + Counter-Phase Pivot (-PIVT)
        if ord("A") <= cp <= ord("Z"):
            lc_cp = cp + 32
            lc_gn = f"sec_lc_{lc_cp}"
            lc_gls = [_make_secession_glyph(src_gl, h_b, tile_w, p, -a) for (p, a) in master_params]
            lc_gls[0].recalcBounds(None)
            glyph_order.append(lc_gn)
            cmap[lc_cp] = lc_gn
            glyf_dict[lc_gn] = lc_gls[0]
            metrics[lc_gn] = (adv, lc_gls[0].xMin if lc_gls[0].numberOfContours > 0 else 0)
            colr_layers[lc_gn] = [(bgn, 1), (lc_gn, 0)]

            lc_pts = [_coords_with_phantoms(g, adv) for g in lc_gls]
            lc_ds = model.getDeltasAndSupports(lc_pts)
            lc_tvs = []
            for delta, support in zip(*lc_ds):
                if not support:
                    continue
                int_delta = [(int(round(dx)), int(round(dy))) for (dx, dy) in delta]
                if any(dx != 0 or dy != 0 for dx, dy in int_delta):
                    lc_tvs.append(TupleVariation(support, int_delta))
            if lc_tvs:
                gvar_variations[lc_gn] = lc_tvs

    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyf_dict)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=820, descent=-180, lineGap=0)
    fb.setupNameTable({
        "copyright": "Copyright 2026 The PocketGull Project Authors (https://github.com/pocketgull-app/pocketgull-font)",
        "familyName": "PocketGull Secession VF",
        "styleName": "Regular",
        "uniqueFontIdentifier": "4.000;PGLL;PocketGullSecessionVF-Regular",
        "fullName": "PocketGull Secession VF Regular",
        "version": "Version 4.000; The PocketGull Project Authors; OFL 1.1",
        "psName": "PocketGullSecessionVF-Regular",
    })
    fb.setupOS2(
        version=4,
        sTypoAscender=820,
        sTypoDescender=-180,
        sTypoLineGap=0,
        usWinAscent=1080,
        usWinDescent=240,
        fsSelection=0x00C0,
    )
    fb.setupPost()

    tt = fb.font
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
    ax_pivt.minValue, ax_pivt.defaultValue, ax_pivt.maxValue = -15.0, 0.0, 15.0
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
        f"{len(colr_layers)} COLR+gvar glyphs | Axes: PULS(0..100) PIVT(-15..15) | OTS: PASS"
    )


if __name__ == "__main__":
    build()
