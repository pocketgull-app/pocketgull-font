#!/usr/bin/env python3
"""
PocketGull Kumiko™ (組子) Production Builder
============================================
1000x1000 UPM seamless modular Japanese wood-lattice tile font (COLR v0 / CPAL).
Type plain ASCII characters in any editor, web page, or PDF to weave seamless
Japanese Kumiko shoji screens, architectural frames, and herbarium borders.

Tile Map (16 seamless 1000x1000 UPM fixed-pitch tiles):
  Lattice Patterns:
    +  Asanoha (Hemp-Leaf Star)
    X  Kaku-Asanoha (Diamond Lattice)
    #  Goma / Shoji Double-Grid
    O  Kikko (Octagon Tortoiseshell Medallion)
    S  Sakura (8-Petal Geometric Blossom)
    D  Hishi (Double Diamond)
    W  Koushi (Vertical Cedar Slats)
    H  Yoko (Horizontal Cedar Slats)
  Seamless Frame & Corner Pieces:
    *  Corner Rosette (4-way joinery block)
    -  Horizontal Border Rail
    |  Vertical Border Rail
    /  Diagonal Brace (SW -> NE)
    \  Diagonal Brace (NW -> SE)
    [  Left End Cap Rail
    ]  Right End Cap Rail
    .  Plain Shoji Washi Paper Tile (subtle outer hairline)

4 Built-In CPAL Palettes:
  0: Hinoki Cedar & Washi Paper     (washi #FBF7EE / wood #A86B36)
  1: Shou Sugi Ban & 24k Gold Leaf  (gold  #D8B252 / wood #1D1916)
  2: Western Red Cedar & Moss       (moss  #19382B / wood #C88A56)
  3: Aizome Indigo & Linen          (linen #F3EFE6 / wood #1E3A5F)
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

OUT_TTF = Path("fonts/foundry/PocketGull-Kumiko.ttf")
OUT_WOFF2 = Path("fonts/foundry/PocketGull-Kumiko.woff2")
OUT_ZIP = Path("fonts/foundry/PocketGull-Kumiko-Pro-v4.0.0.zip")

S = 1000.0
M = 500.0
Q = 250.0
T = 750.0
W_OUT = 68.0  # shared seam border (half on each side -> 68 UPM total when tiled!)
W_IN = 42.0   # primary kumiko wood spoke


def _hex(h: str) -> Tuple[float, float, float, float]:
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, 1.0)


# (color 0 = shoji paper/backing tile, color 1 = carved kumiko wood lattice)
PALETTES = [
    [_hex("#FBF7EE"), _hex("#9E6230")],  # 0: Hinoki Cedar & Washi Paper
    [_hex("#D8B252"), _hex("#1D1916")],  # 1: Shou Sugi Ban & 24k Gold Leaf
    [_hex("#19382B"), _hex("#D29A64")],  # 2: Western Red Cedar & Forest Moss
    [_hex("#F3EFE6"), _hex("#1E3A5F")],  # 3: Aizome Indigo & Unbleached Linen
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
    return [
        _rect(0, 0, S, h),
        _rect(0, S - h, S, S),
        _rect(0, 0, h, S),
        _rect(S - h, 0, S, S),
    ]


def _circle_ring(cx: float, cy: float, r: float, width: float, steps: int = 48) -> pathops.Path:
    """Create a smooth closed stroked circular ring (converted to quadratics for PathOps)."""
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


def _clip_tile(parts: List[pathops.Path]) -> pathops.Path:
    u = _op(pathops.union, parts)
    c = _op(pathops.intersection, [u], [_rect(0, 0, S, S)])
    c.simplify()
    return c


def build_tile_paths() -> Dict[str, pathops.Path]:
    tiles: Dict[str, pathops.Path] = {}

    # '+' Asanoha (Hemp-Leaf Star)
    tiles["+"] = _clip_tile(_frame_seam() + [
        _bar((0, 0), (S, S), W_IN),
        _bar((0, S), (S, 0), W_IN),
        _bar((M, 0), (M, S), W_IN),
        _bar((0, M), (S, M), W_IN),
        _bar((M, 0), (S, M), W_IN * 0.82),
        _bar((S, M), (M, S), W_IN * 0.82),
        _bar((M, S), (0, M), W_IN * 0.82),
        _bar((0, M), (M, 0), W_IN * 0.82),
    ])

    # 'X' Kaku-Asanoha (Diamond Lattice)
    tiles["X"] = _clip_tile(_frame_seam() + [
        _bar((M, 0), (S, M), W_IN),
        _bar((S, M), (M, S), W_IN),
        _bar((M, S), (0, M), W_IN),
        _bar((0, M), (M, 0), W_IN),
        _bar((Q, Q), (T, Q), W_IN * 0.85),
        _bar((T, Q), (T, T), W_IN * 0.85),
        _bar((T, T), (Q, T), W_IN * 0.85),
        _bar((Q, T), (Q, Q), W_IN * 0.85),
    ])

    # '#' Goma / Shoji Double-Grid
    tiles["#"] = _clip_tile(_frame_seam() + [
        _rect(M - W_IN * 0.5, 0, M + W_IN * 0.5, S),
        _rect(0, M - W_IN * 0.5, S, M + W_IN * 0.5),
        _rect(Q - W_IN * 0.35, 0, Q + W_IN * 0.35, S),
        _rect(T - W_IN * 0.35, 0, T + W_IN * 0.35, S),
        _rect(0, Q - W_IN * 0.35, S, Q + W_IN * 0.35),
        _rect(0, T - W_IN * 0.35, S, T + W_IN * 0.35),
    ])

    # 'O' Kikko (Octagon Tortoiseshell Medallion)
    o_pts = [(Q, 0), (T, 0), (S, Q), (S, T), (T, S), (Q, S), (0, T), (0, Q)]
    tiles["O"] = _clip_tile(_frame_seam() + [_bar(o_pts[i], o_pts[(i + 1) % 8], W_IN) for i in range(8)] + [
        _bar((Q, Q), (T, T), W_IN * 0.85),
        _bar((Q, T), (T, Q), W_IN * 0.85),
    ])

    # 'S' Sakura (8-Ray Geometric Star Blossom)
    rays = []
    for k in range(8):
        ang = k * math.pi / 4.0
        px = M + 420 * math.cos(ang)
        py = M + 420 * math.sin(ang)
        rays.append(_bar((M, M), (px, py), W_IN * 0.78))
    ring = [_bar(o_pts[i], o_pts[(i + 1) % 8], W_IN * 0.75) for i in range(8)]
    tiles["S"] = _clip_tile(_frame_seam() + rays + ring + [_rect(M - 85, M - 85, M + 85, M + 85)])

    # 'D' Hishi (Nested Double Diamond)
    tiles["D"] = _clip_tile(_frame_seam() + [
        _bar((M, 0), (S, M), W_IN), _bar((S, M), (M, S), W_IN),
        _bar((M, S), (0, M), W_IN), _bar((0, M), (M, 0), W_IN),
        _bar((M, Q), (T, M), W_IN * 0.85), _bar((T, M), (M, T), W_IN * 0.85),
        _bar((M, T), (Q, M), W_IN * 0.85), _bar((Q, M), (M, Q), W_IN * 0.85),
    ])

    # 'W' Koushi (Vertical Cedar Slats)
    tiles["W"] = _clip_tile(_frame_seam() + [_rect(x - 20, 0, x + 20, S) for x in (200, 400, 600, 800)])

    # 'H' Yoko (Horizontal Cedar Slats)
    tiles["H"] = _clip_tile(_frame_seam() + [_rect(0, y - 20, S, y + 20) for y in (200, 400, 600, 800)])

    # '*' Corner Rosette (4-way joinery anchor)
    tiles["*"] = _clip_tile(_frame_seam() + [
        _rect(140, 140, 860, 210), _rect(140, 790, 860, 860),
        _rect(140, 140, 210, 860), _rect(790, 140, 860, 860),
        _rect(340, 340, 660, 660),
    ])

    # '-' Horizontal Border Rail
    tiles["-"] = _clip_tile([
        _rect(0, M - 52, S, M + 52),
        _rect(0, 160, S, 210),
        _rect(0, 790, S, 840),
    ])

    # '|' Vertical Border Rail
    tiles["|"] = _clip_tile([
        _rect(M - 52, 0, M + 52, S),
        _rect(160, 0, 210, S),
        _rect(790, 0, 840, S),
    ])

    # '/' and '\' Diagonal Braces
    tiles["/"] = _clip_tile(_frame_seam() + [_bar((0, 0), (S, S), W_IN * 1.15)])
    tiles["\\"] = _clip_tile(_frame_seam() + [_bar((0, S), (S, 0), W_IN * 1.15)])

    # '[' and ']' Left / Right End Cap Rails
    tiles["["] = _clip_tile([_rect(160, 160, 230, 840), _rect(160, M - 52, S, M + 52), _rect(160, 160, S, 210), _rect(160, 790, S, 840)])
    tiles["]"] = _clip_tile([_rect(770, 160, 840, 840), _rect(0, M - 52, 840, M + 52), _rect(0, 160, 840, 210), _rect(0, 790, 840, 840)])

    # '.' Plain Shoji Washi Tile
    tiles["."] = _clip_tile(_frame_seam())

    # '~' Seigaiha (Concentric Pacific Ocean Wave Arcs — seamless across adjacent tiles!)
    waves = []
    # Two staggered rows of concentric wave arcs so '~' tiles seamlessly horizontally & vertically
    for cx, cy in ((M, 0.0), (0.0, M), (S, M), (M, S)):
        for r in (160.0, 310.0, 460.0):
            waves.append(_circle_ring(cx, cy, r, 34.0))
    tiles["~"] = _clip_tile(_frame_seam() + waves)

    # '@' Shippo (Seven Treasures — interlocking circular petals)
    shippo = [
        _circle_ring(M, 0.0, 500.0, 40.0),
        _circle_ring(S, M, 500.0, 40.0),
        _circle_ring(M, S, 500.0, 40.0),
        _circle_ring(0.0, M, 500.0, 40.0),
        _circle_ring(M, M, 140.0, 34.0),
    ]
    tiles["@"] = _clip_tile(_frame_seam() + shippo)

    # '1' Top-Left, '2' Top-Right, '3' Bottom-Left, '4' Bottom-Right True Mitered L-Corners
    # Match '-' (y: 160..210, 448..552, 790..840) and '|' (x: 160..210, 448..552, 790..840) seamlessly!
    tiles["1"] = _clip_tile([  # ┌ (connects Right & Down)
        _rect(160, 0, 210, 840), _rect(160, 790, S, 840),
        _rect(448, 0, 552, 552), _rect(448, 448, S, 552),
        _rect(790, 0, 840, 210), _rect(790, 160, S, 210),
    ])
    tiles["2"] = _clip_tile([  # ┐ (connects Left & Down)
        _rect(790, 0, 840, 840), _rect(0, 790, 840, 840),
        _rect(448, 0, 552, 552), _rect(0, 448, 552, 552),
        _rect(160, 0, 210, 210), _rect(0, 160, 210, 210),
    ])
    tiles["3"] = _clip_tile([  # └ (connects Right & Up)
        _rect(160, 160, 210, S), _rect(160, 160, S, 210),
        _rect(448, 448, 552, S), _rect(448, 448, S, 552),
        _rect(790, 790, 840, S), _rect(790, 790, S, 840),
    ])
    tiles["4"] = _clip_tile([  # ┘ (connects Left & Up)
        _rect(790, 160, 840, S), _rect(0, 160, 840, 210),
        _rect(448, 448, 552, S), _rect(0, 448, 552, 552),
        _rect(160, 790, 210, S), _rect(0, 790, 210, 840),
    ])

    return tiles


def build() -> None:
    OUT_TTF.parent.mkdir(parents=True, exist_ok=True)
    tiles = build_tile_paths()
    full_square = _rect(0, 0, S, S)

    fb = FontBuilder(1000, isTTF=True)
    glyph_order = [".notdef", "space", "tile.bg"]
    cmap = {0x20: "space"}
    glyf_dict = {
        ".notdef": TTGlyphPen(None).glyph(),
        "space": TTGlyphPen(None).glyph(),
        "tile.bg": _path_to_ttglyph(full_square),
    }
    metrics = {".notdef": (1000, 0), "space": (1000, 0), "tile.bg": (1000, 0)}
    colr_layers = {}

    for ch, path in tiles.items():
        gn = f"kumiko_{ord(ch)}"
        glyph_order.append(gn)
        cmap[ord(ch)] = gn
        gl = _path_to_ttglyph(path)
        gl.recalcBounds(None)
        glyf_dict[gn] = gl
        metrics[gn] = (1000, gl.xMin if gl.numberOfContours > 0 else 0)
        # Layer 0 = Washi/Gold/Moss backing square (color 0), Layer 1 = Carved wood lattice (color 1)
        colr_layers[gn] = [("tile.bg", 0), (gn, 1)]

    # Map lowercase aliases for convenience (x->X, o->O, s->S, d->D, w->W, h->H)
    for lo, up in (("x", "X"), ("o", "O"), ("s", "S"), ("d", "D"), ("w", "W"), ("h", "H")):
        cmap[ord(lo)] = f"kumiko_{ord(up)}"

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
        fsSelection=0x00C0,  # REGULAR | USE_TYPO_METRICS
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

    # Mirror to public/fonts/foundry/
    pub_dir = Path("public/fonts/foundry")
    if Path("public/fonts").exists():
        pub_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(OUT_TTF, pub_dir / OUT_TTF.name)
        shutil.copy2(OUT_WOFF2, pub_dir / OUT_WOFF2.name)

    # Package Pro ZIP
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
        f"{len(tiles)} seamless 1000x1000 UPM COLR tiles, 4 CPAL palettes"
    )


if __name__ == "__main__":
    build()
