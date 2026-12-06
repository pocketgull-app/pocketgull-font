#!/usr/bin/env python3
"""
PocketGull Secession™ Production Builder (PULS 50 · PIVT 0°)
============================================================
Vienna Secession / Wiener Werkstätte carved figure-ground COLR/CPAL tile font.
Builds:
  - fonts/foundry/PocketGull-Secession.ttf
  - fonts/foundry/PocketGull-Secession.woff2

Engineering invariants:
  - 1000 UPM, USE_TYPO_METRICS (fsSelection bit 7), gasp v1
  - 100% uniform stem weight (sx == sy) with natural proportional tile widths
  - Shared architectural waist horizon (y = 370 UPM) miter notches across all tiles
  - Lowercase a-z mapped to uppercase Secession tiles so mixed-case typing never breaks
  - 4 built-in CPAL palettes (Obsidian/Gold, Forest/Cream, Terracotta/Parchment, Cobalt/Brass)
  - Zero-VM (no fpgm/cvt/prep), 0x3F flag masking, 0 duplicate nodes, 2-byte loca alignment
"""

from __future__ import annotations

import array
import os
import shutil
from pathlib import Path
from typing import Tuple

import pathops
from fontTools import subset
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

SRC = Path("fonts/ttf/PocketGull-Slab-Bold.ttf")
OUT_TTF = Path("fonts/foundry/PocketGull-Secession.ttf")
OUT_WOFF2 = Path("fonts/foundry/PocketGull-Secession.woff2")


def _hex(h: str) -> Tuple[float, float, float, float]:
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, 1.0)


PALETTES = [
    [_hex("#181614"), _hex("#D8B252")],  # 0: Obsidian & 24k Gold
    [_hex("#193B2D"), _hex("#F4EDE0")],  # 1: Wiener Forest & Cream
    [_hex("#7C2D23"), _hex("#F7EFE2")],  # 2: Terracotta & Parchment
    [_hex("#1A2E4C"), _hex("#E2BC64")],  # 3: Secession Cobalt & Brass
]


def _rect(x0: float, y0: float, x1: float, y1: float) -> pathops.Path:
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo((x0, y0))
    pen.lineTo((x1, y0))
    pen.lineTo((x1, y1))
    pen.lineTo((x0, y1))
    pen.closePath()
    return p


def _op(fn, a, b=None) -> pathops.Path:
    out = pathops.Path()
    if b is None:
        fn(a, out.getPen())
    else:
        fn(a, b, out.getPen())
    return out


def _clean_glyph(gl) -> None:
    if hasattr(gl, "program"):
        gl.program.fromBytecode(b"")
    if gl.numberOfContours <= 0 or getattr(gl, "flags", None) is None:
        return
    new_coords, new_flags, new_ends = [], [], []
    start = 0
    for end in gl.endPtsOfContours:
        pts = list(gl.coordinates[start : end + 1])
        fls = [f & 0x3F for f in gl.flags[start : end + 1]]
        c_pts, c_fls = [], []
        for pt, fl in zip(pts, fls):
            if c_pts and pt == c_pts[-1]:
                c_fls[-1] |= fl & 0x01
                continue
            c_pts.append(pt)
            c_fls.append(fl)
        if len(c_pts) > 1 and c_pts[-1] == c_pts[0]:
            c_fls[0] |= c_fls[-1] & 0x01
            c_pts.pop()
            c_fls.pop()
        if len(c_pts) >= 3:
            new_coords.extend(c_pts)
            new_flags.extend(c_fls)
            new_ends.append(len(new_coords) - 1)
        start = end + 1
    if new_ends:
        gl.coordinates = GlyphCoordinates(new_coords)
        gl.flags = array.array("B", new_flags)
        gl.endPtsOfContours = new_ends
        gl.numberOfContours = len(new_ends)
    else:
        gl.numberOfContours = 0


def _glyph_to_path(tt: TTFont, gname: str) -> pathops.Path:
    p = pathops.Path()
    tt.getGlyphSet()[gname].draw(p.getPen())
    return p


def _path_to_ttglyph(p: pathops.Path, glyf_tbl) -> object:
    tt_pen = TTGlyphPen(None)
    cu2qu = Cu2QuPen(tt_pen, max_err=1.5, reverse_direction=False)
    p.draw(cu2qu)
    gl = tt_pen.glyph()
    _clean_glyph(gl)
    gl.recalcBounds(glyf_tbl)
    return gl


def build() -> None:
    OUT_TTF.parent.mkdir(parents=True, exist_ok=True)
    tt = TTFont(str(SRC))

    unis = list(range(0x0020, 0x007F)) + [0x00B7, 0x2013, 0x2014, 0x2018, 0x2019, 0x2022, 0x2116, 0x211E]
    opts = subset.Options()
    opts.layout_features = ["*"]
    opts.glyph_names = True
    opts.hinting = False
    opts.name_IDs = ["*"]
    s = subset.Subsetter(opts)
    s.populate(unicodes=unis)
    s.subset(tt)

    cmap = tt.getBestCmap()
    glyf, hmtx = tt["glyf"], tt["hmtx"]
    gorder = list(tt.getGlyphOrder())
    new_glyphs = []
    colr_layers = {}

    # PULS 50 · PIVT 0° geometry parameters
    TILE_Y0 = -40
    TILE_Y1 = 780
    WAIST_Y = 370
    GAP = 30
    INS = 24.0
    FRAME_W = 19.0
    CORNER_S = 32.0
    NOTCH_LEN = 28.0
    NOTCH_H = 17.0

    h_bounds = _glyph_to_path(tt, cmap[ord("H")]).bounds
    cap_h = max(h_bounds[3] - h_bounds[1], 1.0)
    SC = 485.0 / cap_h
    BASE_Y = ((TILE_Y0 + TILE_Y1) - 485.0) * 0.5

    # Tile all uppercase A-Z, digits 0-9, and key display symbols (& ! ? +)
    tiled_cps = (
        list(range(ord("A"), ord("Z") + 1))
        + list(range(ord("0"), ord("9") + 1))
        + [ord("&"), ord("!"), ord("?"), ord("+"), ord("-"), ord("."), ord(":")]
    )

    for cp in tiled_cps:
        gn = cmap.get(cp)
        if not gn:
            continue
        base = _glyph_to_path(tt, gn)
        if not base.contours:
            continue

        letter = base.transform(SC, 0, 0, SC, 0, 0)
        lb = letter.bounds
        lw = max(lb[2] - lb[0], 1.0)
        tile_w = max(int(round(lw + 240)), 390)
        dx = (tile_w * 0.5) - (lb[0] + lb[2]) * 0.5
        dy = BASE_Y - (h_bounds[1] * SC)
        letter = letter.transform(1, 0, 0, 1, dx, dy)

        outer_tile = _rect(0, TILE_Y0, tile_w, TILE_Y1)
        carved_tile = _op(pathops.difference, [outer_tile], [letter])
        carved_tile.simplify()

        frame_out = _rect(INS, TILE_Y0 + INS, tile_w - INS, TILE_Y1 - INS)
        frame_in = _rect(INS + FRAME_W, TILE_Y0 + INS + FRAME_W, tile_w - INS - FRAME_W, TILE_Y1 - INS - FRAME_W)
        frame = _op(pathops.difference, [frame_out], [frame_in])

        parts = [
            frame,
            letter,
            _rect(INS, TILE_Y0 + INS, INS + CORNER_S, TILE_Y0 + INS + CORNER_S),
            _rect(tile_w - INS - CORNER_S, TILE_Y0 + INS, tile_w - INS, TILE_Y0 + INS + CORNER_S),
            _rect(INS, TILE_Y1 - INS - CORNER_S, INS + CORNER_S, TILE_Y1 - INS),
            _rect(tile_w - INS - CORNER_S, TILE_Y1 - INS - CORNER_S, tile_w - INS, TILE_Y1 - INS),
            _rect(INS, WAIST_Y - NOTCH_H * 0.5, INS + FRAME_W + NOTCH_LEN, WAIST_Y + NOTCH_H * 0.5),
            _rect(tile_w - INS - FRAME_W - NOTCH_LEN, WAIST_Y - NOTCH_H * 0.5, tile_w - INS, WAIST_Y + NOTCH_H * 0.5),
        ]
        accent = _op(pathops.union, parts)
        accent.simplify()

        gl_tile = _path_to_ttglyph(carved_tile, glyf)
        gl_acc = _path_to_ttglyph(accent, glyf)
        adv = tile_w + GAP
        glyf[gn] = gl_tile
        hmtx[gn] = (adv, gl_tile.xMin if gl_tile.numberOfContours > 0 else 0)

        aname = f"{gn}.sec"
        glyf[aname] = gl_acc
        hmtx[aname] = (adv, gl_acc.xMin if gl_acc.numberOfContours > 0 else 0)
        new_glyphs.append(aname)
        colr_layers[gn] = [(gn, 0), (aname, 1)]

    # Map lowercase a-z directly to uppercase Secession tiles so mixed-case typing is seamless
    for cp in range(ord("a"), ord("z") + 1):
        upper_gn = cmap.get(cp - 32)
        if upper_gn:
            for st in tt["cmap"].tables:
                if st.isUnicode():
                    st.cmap[cp] = upper_gn

    # Clean word space width to match tile rhythm
    if "space" in hmtx.metrics:
        hmtx["space"] = (280, 0)

    tt.setGlyphOrder(gorder + new_glyphs)
    for g in gorder:
        _clean_glyph(glyf[g])

    tt["CPAL"] = buildCPAL(PALETTES)
    tt["COLR"] = buildCOLR(colr_layers, version=0)

    # Proper OpenType metadata & metrics (zero clipping: usWinAscent >= head.yMax)
    tt["OS/2"].fsSelection |= 0x0080  # USE_TYPO_METRICS
    tt["OS/2"].sTypoAscender = 820
    tt["OS/2"].sTypoDescender = -180
    tt["OS/2"].usWinAscent = 1080
    tt["OS/2"].usWinDescent = 240
    tt["hhea"].ascent = 820
    tt["hhea"].descent = -180

    name_tbl = tt["name"]
    replacements = {
        0: "Copyright 2026 The PocketGull Project Authors (https://github.com/pocketgull-app/pocketgull-font)",
        1: "PocketGull Secession",
        2: "Regular",
        3: "4.000;PGLL;PocketGullSecession-Regular",
        4: "PocketGull Secession Regular",
        5: "Version 4.000; The PocketGull Project Authors; OFL 1.1",
        6: "PocketGullSecession-Regular",
        16: "PocketGull Secession",
        17: "Regular",
    }
    for nid, val in replacements.items():
        name_tbl.setName(val, nid, 3, 1, 0x0409)
        name_tbl.setName(val, nid, 1, 0, 0)

    # Strip any VM tables if present
    for vm_tbl in ("fpgm", "cvt ", "prep"):
        if vm_tbl in tt:
            del tt[vm_tbl]

    tt["glyf"].padding = 2
    tt.save(str(OUT_TTF))

    tt_w2 = TTFont(str(OUT_TTF))
    tt_w2.flavor = "woff2"
    tt_w2.save(str(OUT_WOFF2))

    # Mirror into public/fonts/foundry/ if public/fonts exists
    pub_dir = Path("public/fonts/foundry")
    if Path("public/fonts").exists():
        pub_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(OUT_TTF, pub_dir / OUT_TTF.name)
        shutil.copy2(OUT_WOFF2, pub_dir / OUT_WOFF2.name)

    print(
        f"Built {OUT_TTF} ({os.path.getsize(OUT_TTF):,} B) + "
        f"{OUT_WOFF2} ({os.path.getsize(OUT_WOFF2):,} B) | "
        f"{len(colr_layers)} COLR tiles, 4 CPAL palettes"
    )


if __name__ == "__main__":
    build()
