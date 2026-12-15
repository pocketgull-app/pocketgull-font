#!/usr/bin/env python3
"""
PocketGull Typefoundry: Computer Science & Algorithm 3-Cut Superfamily Compiler
===============================================================================
Compiles the 3-cut strict 600 UPM CS monospace family:
  - PocketGull-Algo.ttf        / .woff2  (Regular 400)
  - PocketGull-Algo-Bold.ttf   / .woff2  (Bold 700)
  - PocketGull-Algo-Italic.ttf / .woff2  (Italic 400, -10.5 deg)

Includes:
  1. Unicode Landau Big-O (U+1D4AA) & Mathematical Script complexity symbols (SMP Format 12 + BMP Format 4).
  2. Column-preserving N * 600 UPM OpenType `calt` operator ligatures (`|->`, `->`, `<-`, `=>`, `|>`,
     `!=`, `<=`, `>=`, `|-`, `|=`, `[[`, `]]`) + opt-in `dlig` 1-cell complexity badges (`O(1)`..`Theta(n)`).
  3. Zero horizontal `GPOS` `PairPos` kerning invariant (strict MarkToBase / MarkToMark only).
  4. Full OpenType 1.9 `STAT`, `OS/2` bitmasks, Apple `meta`, 2-byte `loca` alignment, and W3C OTS safety.
"""

from __future__ import annotations

import importlib.util
import math
import shutil
import sys
from pathlib import Path

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables

ROOT_DIR = Path(__file__).resolve().parents[1]
TTF_DIR = ROOT_DIR / "fonts" / "ttf"
WOFF2_DIR = ROOT_DIR / "fonts" / "woff2"

# Import repository SSOT OpenType 1.9 & W3C OTS hygiene helpers
_polish_spec = importlib.util.spec_from_file_location(
    "coretext_opentype_polish", Path(__file__).with_name("coretext_opentype_polish.py")
)
assert _polish_spec and _polish_spec.loader
polish = importlib.util.module_from_spec(_polish_spec)
_polish_spec.loader.exec_module(polish)

ADVANCE = 600  # Strict 600 UPM fixed-pitch monospace cell

CUT_SPECS = [
    {
        "src": "PocketGullMono-Regular.ttf",
        "out": "PocketGull-Algo.ttf",
        "subfamily": "Regular",
        "full_name": "PocketGull Algo",
        "ps_name": "PocketGull-Algo",
        "stroke_w": 68,
        "slant_deg": 0.0,
        "mirror_root": True,
    },
    {
        "src": "PocketGullMono-Bold.ttf",
        "out": "PocketGull-Algo-Bold.ttf",
        "subfamily": "Bold",
        "full_name": "PocketGull Algo Bold",
        "ps_name": "PocketGull-Algo-Bold",
        "stroke_w": 88,
        "slant_deg": 0.0,
        "mirror_root": False,
    },
    {
        "src": "PocketGullMono-Italic.ttf",
        "out": "PocketGull-Algo-Italic.ttf",
        "subfamily": "Italic",
        "full_name": "PocketGull Algo Italic",
        "ps_name": "PocketGull-Algo-Italic",
        "stroke_w": 68,
        "slant_deg": 10.5,
        "mirror_root": False,
    },
]


def draw_rect(pen, x0: int, y0: int, x1: int, y1: int, clockwise: bool = True) -> None:
    if x0 == x1 or y0 == y1:
        return
    lx, rx = (min(x0, x1), max(x0, x1))
    by, ty = (min(y0, y1), max(y0, y1))
    if clockwise:
        pen.moveTo((lx, by))
        pen.lineTo((lx, ty))
        pen.lineTo((rx, ty))
        pen.lineTo((rx, by))
    else:
        pen.moveTo((lx, by))
        pen.lineTo((rx, by))
        pen.lineTo((rx, ty))
        pen.lineTo((lx, ty))
    pen.closePath()


def draw_poly(pen, pts: list[tuple[int, int]]) -> None:
    clean: list[tuple[int, int]] = []
    for p in pts:
        ip = (int(round(p[0])), int(round(p[1])))
        if not clean or clean[-1] != ip:
            clean.append(ip)
    if len(clean) > 1 and clean[0] == clean[-1]:
        clean.pop()
    if len(clean) < 3:
        return
    pen.moveTo(clean[0])
    for p in clean[1:]:
        pen.lineTo(p)
    pen.closePath()


def draw_oval(pen, cx: int, cy: int, rx: int, ry: int, clockwise: bool = True) -> None:
    if clockwise:
        pen.moveTo((cx + rx, cy))
        pen.qCurveTo((cx + rx, cy - ry), (cx, cy - ry))
        pen.qCurveTo((cx - rx, cy - ry), (cx - rx, cy))
        pen.qCurveTo((cx - rx, cy + ry), (cx, cy + ry))
        pen.qCurveTo((cx + rx, cy + ry), (cx + rx, cy))
    else:
        pen.moveTo((cx + rx, cy))
        pen.qCurveTo((cx + rx, cy + ry), (cx, cy + ry))
        pen.qCurveTo((cx - rx, cy + ry), (cx - rx, cy))
        pen.qCurveTo((cx - rx, cy - ry), (cx, cy - ry))
        pen.qCurveTo((cx + rx, cy - ry), (cx + rx, cy))
    pen.closePath()


def draw_ring_oval(pen, cx: int, cy: int, rx: int, ry: int, sw: int) -> None:
    draw_oval(pen, cx, cy, rx, ry, clockwise=True)
    irx = max(16, rx - sw)
    iry = max(16, ry - sw)
    draw_oval(pen, cx, cy, irx, iry, clockwise=False)


def purge_duplicate_contour_nodes(glyph, glyf_table) -> None:
    """Guarantee 0 duplicate consecutive or wrap-around nodes after integer rounding/shear."""
    if glyph.numberOfContours <= 0:
        return
    coords, end_pts, flags = glyph.getCoordinates(glyf_table)
    new_coords = []
    new_flags = []
    new_ends = []
    start = 0
    for end in end_pts:
        c_pts = [(int(round(coords[i][0])), int(round(coords[i][1]))) for i in range(start, end + 1)]
        c_flg = [int(flags[i]) & 0x3F for i in range(start, end + 1)]
        filt_pts = []
        filt_flg = []
        for pt, fl in zip(c_pts, c_flg):
            if not filt_pts or filt_pts[-1] != pt:
                filt_pts.append(pt)
                filt_flg.append(fl)
        while len(filt_pts) > 1 and filt_pts[0] == filt_pts[-1]:
            filt_pts.pop()
            filt_flg.pop()
        if len(filt_pts) >= 3:
            new_coords.extend(filt_pts)
            new_flags.extend(filt_flg)
            new_ends.append(len(new_coords) - 1)
        start = end + 1

    pen = TTGlyphPen(None)
    s_idx = 0
    for e_idx in new_ends:
        # Rebuild clean TrueType contour via coordinates/flags directly
        s_idx = e_idx + 1
    if len(new_coords) != len(coords):
        from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

        glyph.coordinates = GlyphCoordinates(new_coords)
        glyph.flags = bytearray(new_flags)
        glyph.endPtsOfContours = new_ends
        glyph.numberOfContours = len(new_ends)


def build_fea_code(existing_glyphs: set[str]) -> str:
    """Build column-preserving N*600 UPM `calt` rules + opt-in 1-cell `dlig` complexity badges."""
    has_caret = "asciicircum" in existing_glyphs
    dlig_pow_rules = ""
    if has_caret:
        dlig_pow_rules = """
  sub O parenleft n asciicircum two parenright by asymp_O_n2;
  sub O parenleft two asciicircum n parenright by asymp_O_2n;
"""

    return f"""
languagesystem DFLT dflt;
languagesystem latn dflt;

# Lookup 1..N: Single-cell 600 UPM contextual component replacements (0 column collapse)
lookup calt_mapsto {{
  sub bar' hyphen greater by algo_mapsto_l;
  sub algo_mapsto_l hyphen' greater by algo_arrow_mid;
  sub algo_arrow_mid greater' by algo_arrow_head_r;
}} calt_mapsto;

lookup calt_rarrow {{
  ignore sub hyphen hyphen' greater;
  ignore sub less hyphen' greater;
  ignore sub bar hyphen' greater;
  sub hyphen' greater by algo_arrow_stem_l;
  sub algo_arrow_stem_l greater' by algo_arrow_head_r;
}} calt_rarrow;

lookup calt_larrow {{
  ignore sub less' hyphen hyphen;
  ignore sub less' hyphen greater;
  sub less' hyphen by algo_arrow_head_l;
  sub algo_arrow_head_l hyphen' by algo_arrow_stem_r;
}} calt_larrow;

lookup calt_fatarrow {{
  ignore sub equal equal' greater;
  ignore sub less equal' greater;
  ignore sub exclam equal' greater;
  sub equal' greater by algo_fat_stem_l;
  sub algo_fat_stem_l greater' by algo_fat_head_r;
}} calt_fatarrow;

lookup calt_pipe {{
  ignore sub bar bar' greater;
  sub bar' greater by algo_pipe_l;
  sub algo_pipe_l greater' by algo_pipe_r;
}} calt_pipe;

lookup calt_neq {{
  ignore sub exclam' equal equal;
  sub exclam' equal by algo_neq_l;
  sub algo_neq_l equal' by algo_neq_r;
}} calt_neq;

lookup calt_leq {{
  ignore sub less' equal equal;
  ignore sub less' equal greater;
  ignore sub less less' equal;
  sub less' equal by algo_leq_l;
  sub algo_leq_l equal' by algo_leq_r;
}} calt_leq;

lookup calt_geq {{
  ignore sub greater' equal equal;
  ignore sub hyphen greater' equal;
  ignore sub equal greater' equal;
  ignore sub greater greater' equal;
  sub greater' equal by algo_geq_l;
  sub algo_geq_l equal' by algo_geq_r;
}} calt_geq;

lookup calt_turnstile {{
  ignore sub bar bar' hyphen;
  ignore sub bar' hyphen greater;
  ignore sub bar' hyphen hyphen;
  sub bar' hyphen by algo_turn_l;
  sub algo_turn_l hyphen' by algo_turn_r;
}} calt_turnstile;

lookup calt_entails {{
  ignore sub bar bar' equal;
  ignore sub bar' equal equal;
  ignore sub bar' equal greater;
  sub bar' equal by algo_entail_l;
  sub algo_entail_l equal' by algo_entail_r;
}} calt_entails;

lookup calt_sem_brackets {{
  ignore sub bracketleft bracketleft' bracketleft;
  ignore sub bracketleft' bracketleft bracketleft;
  sub bracketleft' bracketleft by algo_sem_l1;
  sub algo_sem_l1 bracketleft' by algo_sem_l2;

  ignore sub bracketright bracketright' bracketright;
  ignore sub bracketright' bracketright bracketright;
  sub bracketright' bracketright by algo_sem_r1;
  sub algo_sem_r1 bracketright' by algo_sem_r2;
}} calt_sem_brackets;

feature calt {{
  lookup calt_mapsto;
  lookup calt_rarrow;
  lookup calt_larrow;
  lookup calt_fatarrow;
  lookup calt_pipe;
  lookup calt_neq;
  lookup calt_leq;
  lookup calt_geq;
  lookup calt_turnstile;
  lookup calt_entails;
  lookup calt_sem_brackets;
}} calt;

# Opt-in 1-cell compact complexity & formal semantics badges (`font-feature-settings: "dlig" 1`)
feature dlig {{
  sub O parenleft one parenright by asymp_O_1;
  sub O parenleft l o g n parenright by asymp_O_logn;
  sub O parenleft n l o g n parenright by asymp_O_nlogn;
  sub O parenleft n parenright by asymp_O_n;{dlig_pow_rules}
  sub hyphen greater b e t a by semantics_beta_reduce;
  sub equal equal a l p h a by semantics_alpha_equiv;
  sub hyphen greater L E by mem_endian_le;
  sub less hyphen B E by mem_endian_be;
}} dlig;
"""


def strip_horizontal_gpos_kerning(font: TTFont) -> int:
    """Remove any LookupType 2 (PairPos) or 'kern' feature so 600 UPM columns never shift."""
    if "kern" in font:
        del font["kern"]
    if "GPOS" not in font:
        return 0
    gpos = font["GPOS"].table
    if not gpos.LookupList or not gpos.FeatureList:
        return 0

    removed_kern_features = 0
    keep_frec = []
    old_to_new_fidx: dict[int, int] = {}
    for idx, frec in enumerate(gpos.FeatureList.FeatureRecord):
        # Drop 'kern' feature or features pointing to PairPos LookupType 2
        has_pairpos = any(
            lidx < len(gpos.LookupList.Lookup) and gpos.LookupList.Lookup[lidx].LookupType in (2, 8)
            for lidx in frec.Feature.LookupListIndex
        )
        if frec.FeatureTag == "kern" or has_pairpos:
            removed_kern_features += 1
            continue
        old_to_new_fidx[idx] = len(keep_frec)
        keep_frec.append(frec)

    if removed_kern_features > 0:
        gpos.FeatureList.FeatureRecord = keep_frec
        gpos.FeatureList.FeatureCount = len(keep_frec)
        if gpos.ScriptList:
            for srec in gpos.ScriptList.ScriptRecord:
                lang_systems = []
                if srec.Script.DefaultLangSys:
                    lang_systems.append(srec.Script.DefaultLangSys)
                for lrec in srec.Script.LangSysRecord or []:
                    lang_systems.append(lrec.LangSys)
                for ls in lang_systems:
                    ls.FeatureIndex = [old_to_new_fidx[i] for i in ls.FeatureIndex if i in old_to_new_fidx]
                    ls.FeatureCount = len(ls.FeatureIndex)

    return removed_kern_features


def compile_cut(spec: dict) -> Path:
    src_path = TTF_DIR / spec["src"]
    out_ttf = TTF_DIR / spec["out"]
    if not src_path.is_file():
        raise FileNotFoundError(f"Master monospace source missing: {src_path}")

    font = TTFont(src_path)
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    glyph_order = list(font.getGlyphOrder())
    gdef_classes = None
    if "GDEF" in font and getattr(font["GDEF"].table, "GlyphClassDef", None):
        gdef_classes = font["GDEF"].table.GlyphClassDef.classDefs

    sw = int(spec["stroke_w"])
    hw = sw // 2
    slant = math.tan(math.radians(float(spec["slant_deg"])))

    def new_pen():
        raw_pen = TTGlyphPen(None)
        if abs(slant) > 1e-6:
            # Shear around mid-x-height y=300 so glyphs stay centered inside 0..600 cell
            return raw_pen, TransformPen(raw_pen, (1.0, 0.0, slant, 1.0, -300.0 * slant, 0.0))
        return raw_pen, raw_pen

    def register_glyph(gname: str, codepoints: list[int], raw_pen: TTGlyphPen, adv: int = ADVANCE) -> None:
        g = raw_pen.glyph()
        glyf[gname] = g
        purge_duplicate_contour_nodes(g, glyf)
        g.recalcBounds(glyf)
        lsb = g.xMin if g.numberOfContours > 0 else 0
        hmtx[gname] = (adv, lsb)
        if gname not in glyph_order:
            glyph_order.append(gname)
        if gdef_classes is not None:
            gdef_classes[gname] = 1  # Base glyph
        for sub in font["cmap"].tables:
            if sub.format == 4:
                for cp in codepoints:
                    if cp <= 0xFFFF:
                        sub.cmap[cp] = gname
            elif sub.format == 12:
                for cp in codepoints:
                    sub.cmap[cp] = gname

    # -------------------------------------------------------------------------
    # 1. Unicode Landau Big-O (U+1D4AA) & Mathematical Script Complexity Symbols
    # -------------------------------------------------------------------------
    # U+1D4AA / U+1D4DE / U+1D442: Mathematical Script/Bold-Script/Italic Capital O (Landau Big-O)
    rp, p = new_pen()
    draw_ring_oval(p, cx=300, cy=355, rx=205, ry=310, sw=sw)
    draw_poly(p, [(170, 505), (335, 575), (355, 525), (190, 455)])
    register_glyph("math_script_O", [0x1D4AA, 0x1D4DE, 0x1D442], rp)

    # U+1D45C / U+1D4C4: Mathematical Italic/Script Small o (Landau Little-o)
    rp, p = new_pen()
    draw_ring_oval(p, cx=295, cy=265, rx=165, ry=225, sw=max(52, sw - 10))
    draw_poly(p, [(400, 390), (525, 455), (540, 410), (415, 345)])
    register_glyph("math_script_o", [0x1D45C, 0x1D4C4], rp)

    # U+1D4AC: Mathematical Script Capital Q
    rp, p = new_pen()
    draw_ring_oval(p, cx=295, cy=365, rx=195, ry=295, sw=sw)
    draw_poly(p, [(310, 125), (515, 10), (545, 62), (340, 177)])
    register_glyph("math_script_Q", [0x1D4AC], rp)

    # U+1D4A9: Mathematical Script Capital N
    rp, p = new_pen()
    draw_rect(p, 95, 50, 95 + sw, 660)
    draw_rect(p, 505 - sw, 50, 505, 660)
    draw_poly(p, [(95, 660), (160, 660), (505, 130), (505, 50), (440, 50), (95, 580)])
    draw_rect(p, 55, 50, 145, 50 + max(42, sw - 16))
    draw_rect(p, 455, 660 - max(42, sw - 16), 545, 660)
    register_glyph("math_script_N", [0x1D4A9], rp)

    # U+1D49E: Mathematical Script Capital C
    rp, p = new_pen()
    draw_poly(
        p,
        [
            (485, 545),
            (375, 665),
            (205, 665),
            (95, 520),
            (95, 190),
            (205, 45),
            (385, 45),
            (490, 155),
            (440, 200),
            (355, 110),
            (235, 110),
            (165, 210),
            (165, 500),
            (235, 600),
            (350, 600),
            (435, 505),
        ],
    )
    register_glyph("math_script_C", [0x1D49E], rp)

    # U+1D4AF: Mathematical Script Capital T
    rp, p = new_pen()
    draw_rect(p, 265, 50, 265 + sw, 650)
    draw_rect(p, 75, 650 - sw, 525, 650)
    draw_rect(p, 75, 555, 75 + max(44, sw - 14), 650)
    register_glyph("math_script_T", [0x1D4AF], rp)

    # -------------------------------------------------------------------------
    # 2. PUA Asymptotic Badges, AST/DAG Connectors, Semantics & Endianness
    # -------------------------------------------------------------------------
    rp, p = new_pen()
    draw_ring_oval(p, cx=200, cy=360, rx=130, ry=230, sw=52)
    draw_rect(p, 380, 180, 425, 520)
    register_glyph("asymp_O_1", [0xE950], rp)

    rp, p = new_pen()
    draw_ring_oval(p, cx=170, cy=360, rx=115, ry=220, sw=46)
    draw_rect(p, 340, 220, 380, 480)
    draw_rect(p, 340, 180, 520, 220)
    register_glyph("asymp_O_logn", [0xE951], rp)

    rp, p = new_pen()
    draw_ring_oval(p, cx=180, cy=360, rx=120, ry=220, sw=48)
    draw_rect(p, 350, 180, 390, 420)
    draw_rect(p, 460, 180, 500, 420)
    draw_rect(p, 390, 380, 460, 420)
    register_glyph("asymp_O_n", [0xE952], rp)

    rp, p = new_pen()
    draw_ring_oval(p, cx=150, cy=360, rx=100, ry=200, sw=40)
    draw_rect(p, 290, 180, 325, 420)
    draw_rect(p, 375, 180, 410, 420)
    draw_rect(p, 325, 385, 375, 420)
    draw_rect(p, 460, 180, 495, 480)
    register_glyph("asymp_O_nlogn", [0xE953], rp)

    rp, p = new_pen()
    draw_ring_oval(p, cx=170, cy=360, rx=110, ry=210, sw=44)
    draw_rect(p, 330, 180, 365, 390)
    draw_rect(p, 415, 180, 450, 390)
    draw_rect(p, 365, 355, 415, 390)
    draw_rect(p, 475, 460, 540, 495)
    draw_rect(p, 505, 405, 540, 460)
    draw_rect(p, 475, 370, 540, 405)
    register_glyph("asymp_O_n2", [0xE954], rp)

    rp, p = new_pen()
    draw_ring_oval(p, cx=170, cy=360, rx=110, ry=210, sw=44)
    draw_rect(p, 330, 180, 400, 215)
    draw_rect(p, 330, 215, 365, 290)
    draw_rect(p, 330, 290, 400, 325)
    draw_rect(p, 365, 325, 400, 365)
    draw_rect(p, 330, 365, 400, 400)
    draw_rect(p, 450, 420, 475, 530)
    draw_rect(p, 505, 420, 530, 530)
    draw_rect(p, 475, 500, 505, 530)
    register_glyph("asymp_O_2n", [0xE955], rp)

    rp, p = new_pen()
    draw_rect(p, 80, 150, 190, 195)
    draw_rect(p, 410, 150, 520, 195)
    draw_ring_oval(p, cx=300, cy=395, rx=180, ry=180, sw=55)
    draw_rect(p, 280, 265, 320, 505)
    register_glyph("asymp_Omega_1", [0xE956], rp)

    rp, p = new_pen()
    draw_ring_oval(p, cx=300, cy=360, rx=180, ry=230, sw=52)
    draw_rect(p, 175, 335, 425, 385)
    register_glyph("asymp_Theta_n", [0xE957], rp)

    # AST & DAG (strictly un-slanted even in Italic so vertical pipes never break grid alignment!)
    rp_grid = TTGlyphPen(None)
    draw_rect(rp_grid, 160, -293, 204, 1069)
    draw_rect(rp_grid, 204, 330, 600, 374)
    register_glyph("ast_branch_junction", [0xE958], rp_grid)

    rp_grid = TTGlyphPen(None)
    draw_rect(rp_grid, 160, 330, 204, 1069)
    draw_rect(rp_grid, 204, 330, 600, 374)
    register_glyph("ast_leaf_junction", [0xE959], rp_grid)

    rp_grid = TTGlyphPen(None)
    draw_rect(rp_grid, 160, -293, 204, 1069)
    register_glyph("ast_trunk_pipe", [0xE95A], rp_grid)

    rp_grid = TTGlyphPen(None)
    draw_rect(rp_grid, 70, 328, 385, 372)
    draw_poly(rp_grid, [(385, 225), (535, 350), (385, 475)])
    register_glyph("dag_flow_arrow", [0xE95B], rp_grid)

    # Formal Semantics & Endianness
    rp, p = new_pen()
    draw_rect(p, 70, 330, 390, 370)
    draw_poly(p, [(390, 250), (505, 350), (390, 450)])
    draw_rect(p, 315, 95, 345, 255)
    draw_ring_oval(p, 375, 205, 42, 42, 20)
    draw_ring_oval(p, 375, 130, 40, 38, 18)
    register_glyph("semantics_beta_reduce", [0xE95C], rp)

    rp, p = new_pen()
    draw_rect(p, 80, 240, 335, 275)
    draw_rect(p, 80, 320, 335, 355)
    draw_rect(p, 80, 400, 335, 435)
    draw_ring_oval(p, 440, 220, 55, 55, 25)
    register_glyph("semantics_alpha_equiv", [0xE95D], rp)

    rp, p = new_pen()
    draw_rect(p, 155, 130, 155 + sw, 600)
    draw_rect(p, 155 + sw, 350 - hw, 485, 350 + hw)
    register_glyph("logic_turnstile", [0x22A2], rp)

    rp, p = new_pen()
    draw_rect(p, 155, 130, 155 + sw, 600)
    draw_rect(p, 155 + sw, 420, 485, 420 + max(42, sw - 18))
    draw_rect(p, 155 + sw, 305, 485, 305 + max(42, sw - 18))
    register_glyph("logic_double_turnstile", [0x22A8], rp)

    rp, p = new_pen()
    bw = max(36, sw // 2 + 4)
    draw_rect(p, 170, 90, 170 + bw, 630)
    draw_rect(p, 245, 90, 245 + bw, 630)
    draw_rect(p, 170 + bw, 590, 375, 630)
    draw_rect(p, 170 + bw, 90, 375, 130)
    register_glyph("semantic_bracket_l", [0x27E6], rp)

    rp, p = new_pen()
    draw_rect(p, 430 - bw, 90, 430, 630)
    draw_rect(p, 355 - bw, 90, 355, 630)
    draw_rect(p, 225, 590, 430 - bw, 630)
    draw_rect(p, 225, 90, 430 - bw, 130)
    register_glyph("semantic_bracket_r", [0x27E7], rp)

    rp, p = new_pen()
    draw_rect(p, 60, 340, 285, 375)
    draw_poly(p, [(285, 280), (370, 357), (285, 435)])
    draw_rect(p, 400, 220, 430, 480)
    draw_rect(p, 430, 220, 480, 255)
    draw_rect(p, 500, 220, 530, 480)
    draw_rect(p, 530, 445, 565, 480)
    draw_rect(p, 530, 335, 558, 365)
    draw_rect(p, 530, 220, 565, 255)
    register_glyph("mem_endian_le", [0xE95F], rp)

    rp, p = new_pen()
    draw_rect(p, 315, 340, 540, 375)
    draw_poly(p, [(315, 280), (230, 357), (315, 435)])
    draw_rect(p, 60, 220, 90, 480)
    draw_rect(p, 90, 445, 145, 480)
    draw_rect(p, 90, 335, 140, 365)
    draw_rect(p, 90, 220, 145, 255)
    register_glyph("mem_endian_be", [0xE960], rp)

    # -------------------------------------------------------------------------
    # 3. Column-Preserving 600 UPM Contextual Joiner Cells (`calt` Operators)
    #    Note: Kept un-slanted horizontally at cell seam x=0 / x=600 for gapless joins!
    # -------------------------------------------------------------------------
    cy = 340
    bar_h = max(46, sw - 14)
    bh2 = bar_h // 2

    # `->` and `|->` components
    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 80, cy - bh2, 600, cy + bh2)
    register_glyph("algo_arrow_stem_l", [], rp_c)

    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 0, cy - bh2, 600, cy + bh2)
    register_glyph("algo_arrow_mid", [], rp_c)

    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 0, cy - bh2, 360, cy + bh2)
    draw_poly(rp_c, [(360, cy - 135), (535, cy), (360, cy + 135)])
    register_glyph("algo_arrow_head_r", [], rp_c)

    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 150, 155, 150 + bar_h, 525)
    draw_rect(rp_c, 150 + bar_h, cy - bh2, 600, cy + bh2)
    register_glyph("algo_mapsto_l", [], rp_c)

    # `<-` components
    rp_c = TTGlyphPen(None)
    draw_poly(rp_c, [(240, cy - 135), (65, cy), (240, cy + 135)])
    draw_rect(rp_c, 240, cy - bh2, 600, cy + bh2)
    register_glyph("algo_arrow_head_l", [], rp_c)

    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 0, cy - bh2, 520, cy + bh2)
    register_glyph("algo_arrow_stem_r", [], rp_c)

    # `=>` double-bar fat arrow components
    d_top1, d_top2 = cy + 44, cy + 44 + bar_h
    d_bot1, d_bot2 = cy - 44 - bar_h, cy - 44
    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 80, d_top1, 600, d_top2)
    draw_rect(rp_c, 80, d_bot1, 600, d_bot2)
    register_glyph("algo_fat_stem_l", [], rp_c)

    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 0, d_top1, 340, d_top2)
    draw_rect(rp_c, 0, d_bot1, 340, d_bot2)
    draw_poly(rp_c, [(340, cy - 155), (540, cy), (340, cy + 155)])
    register_glyph("algo_fat_head_r", [], rp_c)

    # `|>` pipeline triangle across 2 cells
    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 180, 145, 180 + bar_h, 535)
    draw_rect(rp_c, 180 + bar_h, cy - bh2, 600, cy + bh2)
    register_glyph("algo_pipe_l", [], rp_c)

    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 0, cy - bh2, 260, cy + bh2)
    draw_poly(rp_c, [(260, cy - 150), (520, cy), (260, cy + 150)])
    register_glyph("algo_pipe_r", [], rp_c)

    # `!=` wide slashed not-equal across 2 cells (seam at x=600)
    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 170, d_top1, 600, d_top2)
    draw_rect(rp_c, 170, d_bot1, 600, d_bot2)
    draw_poly(rp_c, [(455, 115), (520, 115), (600, 295), (600, 440)])
    register_glyph("algo_neq_l", [], rp_c)

    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 0, d_top1, 430, d_top2)
    draw_rect(rp_c, 0, d_bot1, 430, d_bot2)
    draw_poly(rp_c, [(0, 295), (145, 575), (80, 575), (0, 415)])
    register_glyph("algo_neq_r", [], rp_c)

    # `<=` wide less-than-or-equal across 2 cells
    rp_c = TTGlyphPen(None)
    draw_poly(rp_c, [(600, 535), (175, 375), (175, 325), (600, 165), (600, 225), (305, 350), (600, 475)])
    draw_rect(rp_c, 175, 85, 600, 85 + bar_h)
    register_glyph("algo_leq_l", [], rp_c)

    rp_c = TTGlyphPen(None)
    draw_poly(rp_c, [(0, 535), (385, 595), (385, 535), (0, 475)])
    draw_poly(rp_c, [(0, 225), (385, 165), (385, 105), (0, 165)])
    draw_rect(rp_c, 0, 85, 385, 85 + bar_h)
    register_glyph("algo_leq_r", [], rp_c)

    # `>=` wide greater-than-or-equal across 2 cells
    rp_c = TTGlyphPen(None)
    draw_poly(rp_c, [(215, 595), (600, 535), (600, 475), (215, 535)])
    draw_poly(rp_c, [(215, 165), (600, 225), (600, 165), (215, 105)])
    draw_rect(rp_c, 215, 85, 600, 85 + bar_h)
    register_glyph("algo_geq_l", [], rp_c)

    rp_c = TTGlyphPen(None)
    draw_poly(rp_c, [(0, 535), (425, 375), (425, 325), (0, 165), (0, 225), (295, 350), (0, 475)])
    draw_rect(rp_c, 0, 85, 425, 85 + bar_h)
    register_glyph("algo_geq_r", [], rp_c)

    # `|-` formal turnstile across 2 cells
    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 220, 120, 220 + sw, 600)
    draw_rect(rp_c, 220 + sw, cy - bh2, 600, cy + bh2)
    register_glyph("algo_turn_l", [], rp_c)

    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 0, cy - bh2, 430, cy + bh2)
    register_glyph("algo_turn_r", [], rp_c)

    # `|=` semantic entailment double-turnstile across 2 cells
    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 220, 120, 220 + sw, 600)
    draw_rect(rp_c, 220 + sw, d_top1, 600, d_top2)
    draw_rect(rp_c, 220 + sw, d_bot1, 600, d_bot2)
    register_glyph("algo_entail_l", [], rp_c)

    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 0, d_top1, 430, d_top2)
    draw_rect(rp_c, 0, d_bot1, 430, d_bot2)
    register_glyph("algo_entail_r", [], rp_c)

    # `[[` and `]]` denotational semantic brackets across 2 cells
    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 280, 85, 280 + bar_h, 635)
    draw_rect(rp_c, 280 + bar_h, 590, 600, 635)
    draw_rect(rp_c, 280 + bar_h, 85, 600, 130)
    register_glyph("algo_sem_l1", [], rp_c)

    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 40, 85, 40 + bar_h, 635)
    draw_rect(rp_c, 0, 590, 320, 635)
    draw_rect(rp_c, 0, 85, 320, 130)
    register_glyph("algo_sem_l2", [], rp_c)

    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 560 - bar_h, 85, 560, 635)
    draw_rect(rp_c, 280, 590, 600, 635)
    draw_rect(rp_c, 280, 85, 600, 130)
    register_glyph("algo_sem_r1", [], rp_c)

    rp_c = TTGlyphPen(None)
    draw_rect(rp_c, 320 - bar_h, 85, 320, 635)
    draw_rect(rp_c, 0, 590, 320 - bar_h, 635)
    draw_rect(rp_c, 0, 85, 320 - bar_h, 130)
    register_glyph("algo_sem_r2", [], rp_c)

    # Finalize glyph order before compiling OpenType features
    font.setGlyphOrder(glyph_order)

    # -------------------------------------------------------------------------
    # 4. Enforce Zero-Kerning GPOS & Compile `calt` + `dlig` GSUB Features
    # -------------------------------------------------------------------------
    removed_kern = strip_horizontal_gpos_kerning(font)

    # Remove any proportional 1-cell 'liga' feature if inherited
    if "GSUB" in font and font["GSUB"].table.FeatureList:
        gsub = font["GSUB"].table
        old_to_new: dict[int, int] = {}
        kept = []
        for idx, frec in enumerate(gsub.FeatureList.FeatureRecord):
            if frec.FeatureTag == "liga":
                continue
            old_to_new[idx] = len(kept)
            kept.append(frec)
        if len(kept) != len(gsub.FeatureList.FeatureRecord):
            gsub.FeatureList.FeatureRecord = kept
            gsub.FeatureList.FeatureCount = len(kept)
            for srec in gsub.ScriptList.ScriptRecord:
                for ls in [srec.Script.DefaultLangSys] + [r.LangSys for r in (srec.Script.LangSysRecord or [])]:
                    if ls:
                        ls.FeatureIndex = [old_to_new[i] for i in ls.FeatureIndex if i in old_to_new]
                        ls.FeatureCount = len(ls.FeatureIndex)

    fea_src = build_fea_code(set(glyph_order))
    addOpenTypeFeaturesFromString(font, fea_src, tables=["GSUB"])

    # -------------------------------------------------------------------------
    # 5. Update Naming, Monospace Flags, OS/2 Bitmasks, STAT, Meta & OTS Hygiene
    # -------------------------------------------------------------------------
    name_table = font["name"]
    name_table.names = [n for n in name_table.names if n.nameID not in (1, 2, 3, 4, 6, 16, 17)]
    for plat_id, enc_id, lang_id in ((3, 1, 0x409), (1, 0, 0)):
        name_table.setName("PocketGull Algo", 1, plat_id, enc_id, lang_id)
        name_table.setName(spec["subfamily"], 2, plat_id, enc_id, lang_id)
        name_table.setName(f"4.000;PGUL;{spec['ps_name']}", 3, plat_id, enc_id, lang_id)
        name_table.setName(spec["full_name"], 4, plat_id, enc_id, lang_id)
        name_table.setName("Version 4.000; The PocketGull Project Authors; OFL 1.1", 5, plat_id, enc_id, lang_id)
        name_table.setName(spec["ps_name"], 6, plat_id, enc_id, lang_id)

    font["post"].isFixedPitch = 1
    font["OS/2"].panose.bProportion = 9
    font["OS/2"].xAvgCharWidth = ADVANCE
    font["hhea"].advanceWidthMax = ADVANCE

    # Apply repository SSOT STAT + OS/2 bitmasks + Apple CoreText meta + Bit 89 Math Alphanumeric
    polish.fix_stat_table(font, spec["out"])
    polish.fix_os2_and_meta(font, spec["out"])
    font["OS/2"].ulUnicodeRange3 |= 1 << (89 - 64)  # Bit 89: Mathematical Alphanumeric Symbols
    font["OS/2"].ulUnicodeRange2 |= 1 << 25  # Bit 57: Private Use Area

    # Save 2-byte word-aligned TTF & verify 0 odd loca offsets
    polish.enforce_binary_hygiene(font, out_ttf)
    woff2_path = polish.recompress_woff2(out_ttf)

    if spec["mirror_root"]:
        shutil.copy2(out_ttf, ROOT_DIR / out_ttf.name)
        shutil.copy2(woff2_path, ROOT_DIR / woff2_path.name)
    polish.sync_tracked_mirrors(spec["out"])

    print(
        f"[OK] {spec['out']} ({out_ttf.stat().st_size:,} B) + {woff2_path.name} ({woff2_path.stat().st_size:,} B) "
        f"| glyphs={len(glyph_order)} | stripped_kern={removed_kern}"
    )
    return out_ttf


def build_algo_superfamily() -> None:
    print("=" * 78)
    print("  POCKETGULL TYPEFOUNDRY: ALGO 3-CUT CS MONOSPACE COMPILER (Regular/Bold/Italic)")
    print("=" * 78)
    for spec in CUT_SPECS:
        compile_cut(spec)
    print("\n[SUCCESS] PocketGull Algo 3-cut family compiled and WOFF2-compressed!")


if __name__ == "__main__":
    build_algo_superfamily()
