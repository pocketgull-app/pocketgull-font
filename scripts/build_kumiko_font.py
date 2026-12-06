#!/usr/bin/env python3
"""
PocketGull Kumiko™ (組子) Production Builder — Fixed-Pitch 1000x1000 English + Shoji COLR/CPAL
===============================================================================================
One unified fixed-pitch 1000x1000 UPM COLR/CPAL keyboard instrument:
  - A-Z, a-z, &       -> Carved Secession English letter tiles (locked sx == sy stem weight)
  - 1..0 (number row) -> 10 Traditional Japanese Shoji & Kumiko Lattices:
      1 Asanoha · 2 Diamond · 3 Shoji · 4 Kikko · 5 Sakura
      6 Hishi   · 7 Seigaiha · 8 Shippo · 9 Koushi · 0 Yoko
  - [ ] { }           -> True Mitered L-Corners (┌ ┐ └ ┘)
  - - | < > * / \ .   -> Triple Rails, End Caps, Rosette, Braces, Washi Spacer
  - + # ~ @           -> Convenient symbol aliases for Asanoha, Shoji, Seigaiha, Shippo
  - space             -> Continuous framed empty tile so multi-line boxes never break

4 Built-In CPAL Palettes:
  0: Hinoki Washi & Cedar         (#FBF7EE ground / #9E6230 wood)
  1: Shou Sugi Ban & 24k Gold     (#181614 ground / #D8B252 gold)
  2: Wiener Forest & Cream        (#193B2D ground / #F4EDE0 cream)
  3: Aizome Indigo & Linen        (#1B3354 ground / #F2ECE0 linen)
"""

from __future__ import annotations

import array
import math
import os
import shutil
import zipfile
from pathlib import Path
from typing import Dict, List, Tuple

import pathops
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

SRC_LATIN = Path("fonts/ttf/PocketGull-Slab-Bold.ttf")
OUT_TTF = Path("fonts/foundry/PocketGull-Kumiko.ttf")
OUT_WOFF2 = Path("fonts/foundry/PocketGull-Kumiko.woff2")
OUT_ZIP = Path("fonts/foundry/PocketGull-Kumiko-Pro-v4.0.0.zip")

S = 1000.0
M = 500.0
Q = 250.0
T = 750.0
W_OUT = 68.0
W_IN = 42.0


def _hex(h: str) -> Tuple[float, float, float, float]:
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, 1.0)


# (color 0 = tile ground, color 1 = carved kumiko lattice & letterforms)
PALETTES = [
    [_hex("#FBF7EE"), _hex("#9E6230")],  # 0: Hinoki Washi & Cedar
    [_hex("#181614"), _hex("#D8B252")],  # 1: Shou Sugi Ban & 24k Gold
    [_hex("#193B2D"), _hex("#F4EDE0")],  # 2: Wiener Forest & Cream
    [_hex("#1B3354"), _hex("#F2ECE0")],  # 3: Aizome Indigo & Linen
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


def _bar(p0: Tuple[float, float], p1: Tuple[float, float], width: float) -> pathops.Path:
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo(p0)
    pen.lineTo(p1)
    pen.endPath()
    p.stroke(width, pathops.LineCap.SQUARE_CAP, pathops.LineJoin.MITER_JOIN, 4.0)
    p.convertConicsToQuads()
    return p


def _circle_ring(cx: float, cy: float, r: float, width: float, steps: int = 48) -> pathops.Path:
    p = pathops.Path()
    pen = p.getPen()
    for i in range(steps):
        a = (2.0 * math.pi * i) / steps
        pt = (cx + r * math.cos(a), cy + r * math.sin(a))
        if i == 0:
            pen.moveTo(pt)
        else:
            pen.lineTo(pt)
    pen.closePath()
    p.stroke(width, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4.0)
    p.convertConicsToQuads()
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


def _path_to_ttglyph(p: pathops.Path) -> object:
    tt_pen = TTGlyphPen(None)
    cu2qu = Cu2QuPen(tt_pen, max_err=1.5, reverse_direction=False)
    p.draw(cu2qu)
    gl = tt_pen.glyph()
    _clean_glyph(gl)
    return gl


def _frame_seam() -> List[pathops.Path]:
    h = W_OUT * 0.5
    return [_rect(0, 0, S, h), _rect(0, S - h, S, S), _rect(0, 0, h, S), _rect(S - h, 0, S, S)]


def _clip_tile(parts: List[pathops.Path]) -> pathops.Path:
    u = _op(pathops.union, parts)
    c = _op(pathops.intersection, [u], [_rect(0, 0, S, S)])
    c.simplify()
    return c


def build_tile_paths() -> Dict[str, pathops.Path]:
    tiles: Dict[str, pathops.Path] = {}
    o_pts = [(Q, 0), (T, 0), (S, Q), (S, T), (T, S), (Q, S), (0, T), (0, Q)]

    # 10 Traditional Shoji & Kumiko Lattices (mapped to 1..0)
    tiles["1"] = _clip_tile(_frame_seam() + [  # Asanoha
        _bar((0, 0), (S, S), W_IN), _bar((0, S), (S, 0), W_IN),
        _bar((M, 0), (M, S), W_IN), _bar((0, M), (S, M), W_IN),
        _bar((M, 0), (S, M), W_IN * 0.82), _bar((S, M), (M, S), W_IN * 0.82),
        _bar((M, S), (0, M), W_IN * 0.82), _bar((0, M), (M, 0), W_IN * 0.82),
    ])
    tiles["2"] = _clip_tile(_frame_seam() + [  # Kaku-Asanoha Diamond
        _bar((M, 0), (S, M), W_IN), _bar((S, M), (M, S), W_IN),
        _bar((M, S), (0, M), W_IN), _bar((0, M), (M, 0), W_IN),
        _bar((Q, Q), (T, Q), W_IN * 0.85), _bar((T, Q), (T, T), W_IN * 0.85),
        _bar((T, T), (Q, T), W_IN * 0.85), _bar((Q, T), (Q, Q), W_IN * 0.85),
    ])
    tiles["3"] = _clip_tile(_frame_seam() + [  # Goma / Shoji Double-Grid
        _rect(M - W_IN * 0.5, 0, M + W_IN * 0.5, S), _rect(0, M - W_IN * 0.5, S, M + W_IN * 0.5),
        _rect(Q - W_IN * 0.35, 0, Q + W_IN * 0.35, S), _rect(T - W_IN * 0.35, 0, T + W_IN * 0.35, S),
        _rect(0, Q - W_IN * 0.35, S, Q + W_IN * 0.35), _rect(0, T - W_IN * 0.35, S, T + W_IN * 0.35),
    ])
    tiles["4"] = _clip_tile(_frame_seam() + [_bar(o_pts[i], o_pts[(i + 1) % 8], W_IN) for i in range(8)] + [
        _bar((Q, Q), (T, T), W_IN * 0.85), _bar((Q, T), (T, Q), W_IN * 0.85),
    ])  # Kikko
    rays = [_bar((M, M), (M + 420 * math.cos(k * math.pi / 4.0), M + 420 * math.sin(k * math.pi / 4.0)), W_IN * 0.78) for k in range(8)]
    ring = [_bar(o_pts[i], o_pts[(i + 1) % 8], W_IN * 0.75) for i in range(8)]
    tiles["5"] = _clip_tile(_frame_seam() + rays + ring + [_rect(M - 85, M - 85, M + 85, M + 85)])  # Sakura
    tiles["6"] = _clip_tile(_frame_seam() + [  # Hishi
        _bar((M, 0), (S, M), W_IN), _bar((S, M), (M, S), W_IN),
        _bar((M, S), (0, M), W_IN), _bar((0, M), (M, 0), W_IN),
        _bar((M, Q), (T, M), W_IN * 0.85), _bar((T, M), (M, T), W_IN * 0.85),
        _bar((M, T), (Q, M), W_IN * 0.85), _bar((Q, M), (M, Q), W_IN * 0.85),
    ])
    waves = [_circle_ring(cx, cy, r, 34.0) for (cx, cy) in ((M, 0.0), (0.0, M), (S, M), (M, S)) for r in (160.0, 310.0, 460.0)]
    tiles["7"] = _clip_tile(_frame_seam() + waves)  # Seigaiha
    tiles["8"] = _clip_tile(_frame_seam() + [  # Shippo
        _circle_ring(M, 0.0, 500.0, 40.0), _circle_ring(S, M, 500.0, 40.0),
        _circle_ring(M, S, 500.0, 40.0), _circle_ring(0.0, M, 500.0, 40.0),
        _circle_ring(M, M, 140.0, 34.0),
    ])
    tiles["9"] = _clip_tile(_frame_seam() + [_rect(x - 20, 0, x + 20, S) for x in (200, 400, 600, 800)])  # Koushi
    tiles["0"] = _clip_tile(_frame_seam() + [_rect(0, y - 20, S, y + 20) for y in (200, 400, 600, 800)])  # Yoko

    # Mitered L-Corners ([ ] { }) + Rails (- |) + End Caps (< >) + Rosette (*) + Braces (/ \) + Spacer (.)
    tiles["["] = _clip_tile([_rect(160, 0, 210, 840), _rect(160, 790, S, 840), _rect(448, 0, 552, 552), _rect(448, 448, S, 552), _rect(790, 0, 840, 210), _rect(790, 160, S, 210)])
    tiles["]"] = _clip_tile([_rect(790, 0, 840, 840), _rect(0, 790, 840, 840), _rect(448, 0, 552, 552), _rect(0, 448, 552, 552), _rect(160, 0, 210, 210), _rect(0, 160, 210, 210)])
    tiles["{"] = _clip_tile([_rect(160, 160, 210, S), _rect(160, 160, S, 210), _rect(448, 448, 552, S), _rect(448, 448, S, 552), _rect(790, 790, 840, S), _rect(790, 790, S, 840)])
    tiles["}"] = _clip_tile([_rect(790, 160, 840, S), _rect(0, 160, 840, 210), _rect(448, 448, 552, S), _rect(0, 448, 552, 552), _rect(160, 790, 210, S), _rect(0, 790, 210, 840)])
    tiles["-"] = _clip_tile([_rect(0, M - 52, S, M + 52), _rect(0, 160, S, 210), _rect(0, 790, S, 840)])
    tiles["|"] = _clip_tile([_rect(M - 52, 0, M + 52, S), _rect(160, 0, 210, S), _rect(790, 0, 840, S)])
    tiles["<"] = _clip_tile([_rect(160, 160, 230, 840), _rect(160, M - 52, S, M + 52), _rect(160, 160, S, 210), _rect(160, 790, S, 840)])
    tiles[">"] = _clip_tile([_rect(770, 160, 840, 840), _rect(0, M - 52, 840, M + 52), _rect(0, 160, 840, 210), _rect(0, 790, 840, 840)])
    tiles["*"] = _clip_tile(_frame_seam() + [_rect(140, 140, 860, 210), _rect(140, 790, 860, 860), _rect(140, 140, 210, 860), _rect(790, 140, 860, 860), _rect(340, 340, 660, 660)])
    tiles["/"] = _clip_tile(_frame_seam() + [_bar((0, 0), (S, S), W_IN * 1.15)])
    tiles["\\"] = _clip_tile(_frame_seam() + [_bar((0, S), (S, 0), W_IN * 1.15)])
    tiles["."] = _clip_tile(_frame_seam())

    return tiles


def build() -> None:
    OUT_TTF.parent.mkdir(parents=True, exist_ok=True)
    tiles = build_tile_paths()
    src_tt = TTFont(str(SRC_LATIN))
    src_cmap = src_tt.getBestCmap()

    def g2p(gname: str) -> pathops.Path:
        p = pathops.Path()
        src_tt.getGlyphSet()[gname].draw(p.getPen())
        return p

    fb = FontBuilder(1000, isTTF=True)
    glyph_order = [".notdef", "space", "tile.bg"]
    cmap: Dict[int, str] = {0x20: "space"}
    bg_gl = _path_to_ttglyph(_rect(0, 0, S, S))
    bg_gl.recalcBounds(None)
    sp_gl = _path_to_ttglyph(tiles["."])
    sp_gl.recalcBounds(None)
    glyf_dict = {".notdef": TTGlyphPen(None).glyph(), "space": sp_gl, "tile.bg": bg_gl}
    metrics = {".notdef": (1000, 0), "space": (1000, 0), "tile.bg": (1000, 0)}
    colr_layers = {"space": [("tile.bg", 0), ("space", 1)]}

    # 1. Kumiko 1..0 + frame tiles
    for ch, path in tiles.items():
        gn = f"kum_{ord(ch)}"
        glyph_order.append(gn)
        cmap[ord(ch)] = gn
        gl = _path_to_ttglyph(path)
        gl.recalcBounds(None)
        glyf_dict[gn] = gl
        metrics[gn] = (1000, gl.xMin if gl.numberOfContours > 0 else 0)
        colr_layers[gn] = [("tile.bg", 0), (gn, 1)]

    # Symbol aliases (+ -> 1 Asanoha, # -> 3 Shoji, ~ -> 7 Seigaiha, @ -> 8 Shippo)
    for alias, target in (("+", "1"), ("#", "3"), ("~", "7"), ("@", "8")):
        cmap[ord(alias)] = f"kum_{ord(target)}"

    # 2. English Secession letter tiles (A-Z, a-z, &) locked to exact 1000x1000 & sx == sy
    h_b = g2p(src_cmap[ord("H")]).bounds
    SC = 540.0 / max(h_b[3] - h_b[1], 1.0)
    BASE_Y = (1000.0 - 540.0) * 0.5
    SEAM_H = W_OUT * 0.5

    for cp in list(range(ord("A"), ord("Z") + 1)) + [ord("&")]:
        base = g2p(src_cmap[cp])
        letter = base.transform(SC, 0, 0, SC, 0, 0)
        lb = letter.bounds
        dx = 500.0 - (lb[0] + lb[2]) * 0.5
        dy = BASE_Y - (h_b[1] * SC)
        letter = letter.transform(1, 0, 0, 1, dx, dy)
        parts = _frame_seam() + [
            _rect(SEAM_H, SEAM_H, SEAM_H + 34, SEAM_H + 34),
            _rect(1000 - SEAM_H - 34, SEAM_H, 1000 - SEAM_H, SEAM_H + 34),
            _rect(SEAM_H, 1000 - SEAM_H - 34, SEAM_H + 34, 1000 - SEAM_H),
            _rect(1000 - SEAM_H - 34, 1000 - SEAM_H - 34, 1000 - SEAM_H, 1000 - SEAM_H),
            _rect(SEAM_H, 488, SEAM_H + 40, 512),
            _rect(1000 - SEAM_H - 40, 488, 1000 - SEAM_H, 512),
            letter,
        ]
        acc = _op(pathops.union, parts)
        acc.simplify()
        gn = f"sec_{cp}"
        gl = _path_to_ttglyph(acc)
        gl.recalcBounds(None)
        glyph_order.append(gn)
        cmap[cp] = gn
        glyf_dict[gn] = gl
        metrics[gn] = (1000, gl.xMin if gl.numberOfContours > 0 else 0)
        colr_layers[gn] = [("tile.bg", 0), (gn, 1)]

    for cp in range(ord("a"), ord("z") + 1):
        cmap[cp] = f"sec_{cp - 32}"

    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyf_dict)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1000, descent=0, lineGap=0)
    fb.setupNameTable({
        "copyright": "Copyright 2026 The PocketGull Project Authors (https://github.com/pocketgull-app/pocketgull-font)",
        "familyName": "PocketGull Kumiko",
        "styleName": "Regular",
        "uniqueFontIdentifier": "4.000;PGLL;PocketGullKumiko-Regular",
        "fullName": "PocketGull Kumiko Regular",
        "version": "Version 4.000; The PocketGull Project Authors; OFL 1.1",
        "psName": "PocketGullKumiko-Regular",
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
    tt["CPAL"] = buildCPAL(PALETTES)
    tt["COLR"] = buildCOLR(colr_layers, version=0)
    tt["glyf"].padding = 2
    tt.save(str(OUT_TTF))

    tt_w2 = TTFont(str(OUT_TTF))
    tt_w2.flavor = "woff2"
    tt_w2.save(str(OUT_WOFF2))

    pub_dir = Path("public/fonts/foundry")
    if Path("public/fonts").exists():
        pub_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(OUT_TTF, pub_dir / OUT_TTF.name)
        shutil.copy2(OUT_WOFF2, pub_dir / OUT_WOFF2.name)

    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(OUT_TTF, OUT_TTF.name)
        zf.write(OUT_WOFF2, OUT_WOFF2.name)
        lic = Path("fonts/foundry/COMMERCIAL_FOUNDRY_LICENSE.txt")
        if lic.exists():
            zf.write(lic, lic.name)

    print(
        f"Built {OUT_TTF} ({os.path.getsize(OUT_TTF):,} B) + "
        f"{OUT_WOFF2} ({os.path.getsize(OUT_WOFF2):,} B) + "
        f"{OUT_ZIP} ({os.path.getsize(OUT_ZIP):,} B) | "
        f"{len(colr_layers)} fixed-pitch 1000x1000 COLR glyphs, 4 CPAL palettes"
    )


if __name__ == "__main__":
    build()
