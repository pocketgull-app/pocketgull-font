#!/usr/bin/env python3
"""
PocketGull Typefoundry: Master Genome & Bioinformatics Font Compiler (v4.000)
=============================================================================
Compiles 'PocketGull-Genome.ttf' and 'PocketGull-Genome.woff2' from the v4.0.1
'PocketGullMono-Regular.ttf' master (6,870+ glyphs) with:
  1. Strict 600 UPM fixed-pitch monospace cell (preserving 0-advance combining marks).
  2. Zero horizontal GPOS PairPos kerning & zero proportional 1-cell 'liga' collapse.
  3. Column-preserving N * 600 UPM OpenType `calt` rules (`->`, `<-`, Watson-Crick
     `A==T` / `A==U` double H-bond rungs, `G===C` triple H-bond rungs) + opt-in
     `dlig` 1-cell badges (`[NGG]`, `m5C`, `m6A`, `/DSB/`), merged non-destructively
     into all 32 inherited superfamily GSUB features.
  4. Full BMP Format 4 + SMP Format 12 `cmap` registration (including U+1F9EC DNA),
     OpenType 1.9 `STAT`/`OS/2`/`meta` hygiene, 2-byte `loca` alignment, and W3C OTS safety.
"""

from __future__ import annotations

import importlib.util
import shutil
import sys
from pathlib import Path

from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

ROOT_DIR = Path(__file__).resolve().parents[1]
TTF_DIR = ROOT_DIR / "fonts" / "ttf"
WOFF2_DIR = ROOT_DIR / "fonts" / "woff2"

SRC_MONO = TTF_DIR / "PocketGullMono-Regular.ttf"
OUT_TTF = TTF_DIR / "PocketGull-Genome.ttf"
OUT_WOFF2 = WOFF2_DIR / "PocketGull-Genome.woff2"
ROOT_TTF = ROOT_DIR / "PocketGull-Genome.ttf"
ROOT_WOFF2 = ROOT_DIR / "PocketGull-Genome.woff2"

_polish_spec = importlib.util.spec_from_file_location(
    "coretext_opentype_polish", Path(__file__).with_name("coretext_opentype_polish.py")
)
assert _polish_spec and _polish_spec.loader
polish = importlib.util.module_from_spec(_polish_spec)
_polish_spec.loader.exec_module(polish)

ADVANCE = 600      # Strict 600 UPM fixed-pitch monospace cell
AXIS_HEIGHT = 340  # Mathematical & operator alignment centerline
STROKE_W = 68      # Standard stroke weight
HW = STROKE_W // 2


def draw_rect(pen, x0: int, y0: int, x1: int, y1: int, clockwise: bool = True) -> None:
    if x0 == x1 or y0 == y1:
        return
    lx, rx = min(x0, x1), max(x0, x1)
    by, ty = min(y0, y1), max(y0, y1)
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


def draw_circle(pen, cx: int, cy: int, r: int, clockwise: bool = True) -> None:
    if clockwise:
        pen.moveTo((cx + r, cy))
        pen.qCurveTo((cx + r, cy - r), (cx, cy - r))
        pen.qCurveTo((cx - r, cy - r), (cx - r, cy))
        pen.qCurveTo((cx - r, cy + r), (cx, cy + r))
        pen.qCurveTo((cx + r, cy + r), (cx + r, cy))
    else:
        pen.moveTo((cx + r, cy))
        pen.qCurveTo((cx + r, cy + r), (cx, cy + r))
        pen.qCurveTo((cx - r, cy + r), (cx - r, cy))
        pen.qCurveTo((cx - r, cy - r), (cx, cy - r))
        pen.qCurveTo((cx + r, cy - r), (cx + r, cy))
    pen.closePath()


def build_genome_fea() -> str:
    """Column-preserving N*600 UPM `calt` rules + opt-in 1-cell `dlig` bioinformatics badges."""
    return """
languagesystem DFLT dflt;
languagesystem latn dflt;

@WC_DOUBLE = [A T U a t u];
@WC_TRIPLE = [G C g c];

lookup calt_genome_rarrow {
  ignore sub hyphen hyphen' greater;
  ignore sub less hyphen' greater;
  sub hyphen' greater by genome_arrow_stem_l;
  sub genome_arrow_stem_l greater' by genome_arrow_head_r;
} calt_genome_rarrow;

lookup calt_genome_larrow {
  ignore sub less' hyphen hyphen;
  ignore sub less' hyphen greater;
  sub less' hyphen by genome_arrow_head_l;
  sub genome_arrow_head_l hyphen' by genome_arrow_stem_r;
} calt_genome_larrow;

# Watson-Crick 3-cell triple hydrogen bond (G===C / C===G -> 1800 UPM, zero code side-effects)
lookup calt_genome_hbond3 {
  sub @WC_TRIPLE equal' equal equal @WC_TRIPLE by genome_hbond3_l;
  sub genome_hbond3_l equal' equal @WC_TRIPLE by genome_hbond3_m;
  sub genome_hbond3_m equal' @WC_TRIPLE by genome_hbond3_r;
} calt_genome_hbond3;

# Watson-Crick 2-cell double hydrogen bond (A==T / T==A / A==U / U==A -> 1200 UPM)
lookup calt_genome_hbond2 {
  ignore sub @WC_DOUBLE equal' equal equal;
  sub @WC_DOUBLE equal' equal @WC_DOUBLE by genome_hbond2_l;
  sub genome_hbond2_l equal' @WC_DOUBLE by genome_hbond2_r;
} calt_genome_hbond2;

feature calt {
  lookup calt_genome_rarrow;
  lookup calt_genome_larrow;
  lookup calt_genome_hbond3;
  lookup calt_genome_hbond2;
} calt;

feature dlig {
  sub bracketleft N G G bracketright by pam_motif_badge;
  sub m five C by epigenetic_m5c;
  sub m six A by epigenetic_m6a;
  sub slash D S B slash by crispr_dsb_scissors;
} dlig;
"""


def build_genome_font() -> Path:
    print("=" * 78)
    print("  POCKETGULL TYPEFOUNDRY: CLINICAL GENOMICS & BIOINFORMATICS COMPILER (v4.000)")
    print("=" * 78)

    if not SRC_MONO.is_file():
        print(f"[ERROR] Master monospace font missing: {SRC_MONO}")
        sys.exit(1)

    font = TTFont(str(SRC_MONO))
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    cmap_subtables = font["cmap"].tables
    glyph_order = list(font.getGlyphOrder())
    gdef_classes = None
    if "GDEF" in font and getattr(font["GDEF"].table, "GlyphClassDef", None):
        gdef_classes = font["GDEF"].table.GlyphClassDef.classDefs

    def register_glyph(gname: str, codepoints: list[int], pen: TTGlyphPen) -> None:
        g = pen.glyph()
        polish.purge_duplicate_contour_nodes(g, glyf)
        glyf[gname] = g
        g.recalcBounds(glyf)
        lsb = g.xMin if g.numberOfContours > 0 else 0
        hmtx[gname] = (ADVANCE, lsb)
        if gname not in glyph_order:
            glyph_order.append(gname)
        if gdef_classes is not None:
            gdef_classes[gname] = 1  # BaseGlyph (spacing 600 UPM)
        for st in cmap_subtables:
            for cp in codepoints:
                if st.format == 4:
                    if cp <= 0xFFFF:
                        st.cmap[cp] = gname
                elif st.format == 12:
                    st.cmap[cp] = gname

    # -------------------------------------------------------------------------
    # 1. Standalone CRISPR-Cas9, Epigenetics & Genomics Glyphs (600 UPM)
    # -------------------------------------------------------------------------
    # Glyph 1: CRISPR Double-Strand Break (DSB) Cleavage Scissors (U+2702, U+E920)
    pen = TTGlyphPen(None)
    draw_circle(pen, 300, 350, 42, clockwise=True)
    draw_circle(pen, 300, 350, 42 - HW, clockwise=False)
    draw_poly(pen, [(290, 350), (490, 620), (466, 638), (272, 366)])
    draw_poly(pen, [(290, 350), (490, 80), (466, 62), (272, 334)])
    draw_circle(pen, 175, 525, 78, clockwise=True)
    draw_circle(pen, 175, 525, 78 - 44, clockwise=False)
    draw_poly(pen, [(232, 472), (294, 366), (276, 350), (214, 456)])
    draw_circle(pen, 175, 175, 78, clockwise=True)
    draw_circle(pen, 175, 175, 78 - 44, clockwise=False)
    draw_poly(pen, [(232, 228), (294, 334), (276, 350), (214, 244)])
    register_glyph("crispr_dsb_scissors", [0x2702, 0xE920], pen)

    # Glyph 2: PAM Motif Bracket Badge [NGG] (U+E921)
    pen = TTGlyphPen(None)
    draw_poly(pen, [(76, 100), (76, 600), (168, 600), (168, 540), (136, 540), (136, 160), (168, 160), (168, 100)])
    draw_poly(pen, [(432, 100), (432, 160), (464, 160), (464, 540), (432, 540), (432, 600), (524, 600), (524, 100)])
    draw_poly(pen, [(215, 200), (300, 355), (385, 200), (325, 200), (300, 255), (275, 200)])
    draw_rect(pen, 205, 415, 395, 467)
    draw_rect(pen, 245, 500, 355, 552)
    register_glyph("pam_motif_badge", [0xE921], pen)

    # Glyph 3: sgRNA Hairpin Stem-Loop (U+E922)
    pen = TTGlyphPen(None)
    draw_circle(pen, 300, 505, 115, clockwise=True)
    draw_circle(pen, 300, 505, 115 - 52, clockwise=False)
    draw_rect(pen, 212, 60, 260, 395)
    draw_rect(pen, 340, 60, 388, 395)
    for ry in (120, 210, 300):
        draw_rect(pen, 260, ry - 20, 340, ry + 20)
    register_glyph("sgrna_hairpin_loop", [0xE922], pen)

    # Glyph 4: Hydrogen Bond Pairing Badge: Double H-Bond A=T (U+E923)
    pen = TTGlyphPen(None)
    draw_rect(pen, 96, 140, 152, 560)
    draw_rect(pen, 448, 140, 504, 560)
    draw_rect(pen, 152, 390, 448, 438)
    draw_rect(pen, 152, 262, 448, 310)
    register_glyph("hbond_double_at", [0xE923], pen)

    # Glyph 5: Hydrogen Bond Pairing Badge: Triple H-Bond G≡C (U+E924)
    pen = TTGlyphPen(None)
    draw_rect(pen, 96, 140, 152, 560)
    draw_rect(pen, 448, 140, 504, 560)
    draw_rect(pen, 152, 426, 448, 470)
    draw_rect(pen, 152, 328, 448, 372)
    draw_rect(pen, 152, 230, 448, 274)
    register_glyph("hbond_triple_gc", [0xE924], pen)

    # Glyph 6: Wobble Base Pair G·U (U+E925)
    pen = TTGlyphPen(None)
    draw_rect(pen, 96, 140, 152, 560)
    draw_rect(pen, 448, 140, 504, 560)
    draw_circle(pen, 300, 350, 46, clockwise=True)
    register_glyph("wobble_pair_gu", [0xE925], pen)

    # Glyph 7: Centromere Constriction Symbol (U+E926)
    pen = TTGlyphPen(None)
    draw_poly(pen, [(155, 600), (445, 600), (336, 350), (445, 100), (155, 100), (264, 350)])
    draw_poly(pen, [(215, 548), (288, 370), (312, 370), (385, 548)][::-1])
    draw_poly(pen, [(215, 152), (385, 152), (312, 330), (288, 330)][::-1])
    register_glyph("chromosome_centromere", [0xE926], pen)

    # Glyph 8: Telomere Cap Symbol (U+E927) — Non-overlapping hollow U-dome
    pen = TTGlyphPen(None)
    pen.moveTo((160, 100))
    pen.lineTo((160, 380))
    pen.qCurveTo((160, 520), (300, 520))
    pen.qCurveTo((440, 520), (440, 380))
    pen.lineTo((440, 100))
    pen.closePath()
    pen.moveTo((224, 164))
    pen.lineTo((376, 164))
    pen.lineTo((376, 380))
    pen.qCurveTo((376, 456), (300, 456))
    pen.qCurveTo((224, 456), (224, 380))
    pen.closePath()
    register_glyph("chromosome_telomere", [0xE927], pen)

    # Glyph 9: Epigenetic 5-Methylcytosine m5C Badge (U+E928) — Decomposed non-overlapping contours
    pen = TTGlyphPen(None)
    glyf["m"].draw(TransformPen(pen, (0.30, 0, 0, 0.30, 22, 485)), glyf)
    glyf["five"].draw(TransformPen(pen, (0.26, 0, 0, 0.26, 185, 485)), glyf)
    glyf["C"].draw(TransformPen(pen, (0.62, 0, 0, 0.62, 215, 0)), glyf)
    register_glyph("epigenetic_m5c", [0xE928], pen)

    # Glyph 10: Epigenetic N6-Methyladenosine m6A Badge (U+E929) — Decomposed non-overlapping contours
    pen = TTGlyphPen(None)
    glyf["m"].draw(TransformPen(pen, (0.30, 0, 0, 0.30, 22, 485)), glyf)
    glyf["six"].draw(TransformPen(pen, (0.26, 0, 0, 0.26, 185, 485)), glyf)
    glyf["A"].draw(TransformPen(pen, (0.60, 0, 0, 0.60, 220, 0)), glyf)
    register_glyph("epigenetic_m6a", [0xE929], pen)

    # Glyph 11: 5' to 3' Directional Indicator (U+E92A)
    pen = TTGlyphPen(None)
    draw_rect(pen, 88, AXIS_HEIGHT - 88, 148, AXIS_HEIGHT + 88)
    draw_rect(pen, 148, AXIS_HEIGHT - 26, 380, AXIS_HEIGHT + 26)
    draw_poly(pen, [(380, AXIS_HEIGHT - 125), (528, AXIS_HEIGHT), (380, AXIS_HEIGHT + 125)])
    register_glyph("strand_5to3_arrow", [0xE92A], pen)

    # Glyph 12: 3' to 5' Directional Indicator (U+E92B)
    pen = TTGlyphPen(None)
    draw_poly(pen, [(220, AXIS_HEIGHT - 125), (72, AXIS_HEIGHT), (220, AXIS_HEIGHT + 125)])
    draw_rect(pen, 220, AXIS_HEIGHT - 26, 452, AXIS_HEIGHT + 26)
    draw_rect(pen, 452, AXIS_HEIGHT - 88, 512, AXIS_HEIGHT + 88)
    register_glyph("strand_3to5_arrow", [0xE92B], pen)

    # Glyph 13: Chromosomal Translocation Reciprocal Symbol (U+E92C)
    pen = TTGlyphPen(None)
    pen.moveTo((100, 520))
    pen.qCurveTo((280, 385), (420, 500))
    pen.lineTo((420, 444))
    pen.qCurveTo((280, 329), (100, 464))
    pen.closePath()
    draw_poly(pen, [(405, 545), (515, 505), (415, 420)])
    pen.moveTo((100, 236))
    pen.qCurveTo((280, 371), (420, 256))
    pen.lineTo((420, 200))
    pen.qCurveTo((280, 315), (100, 180))
    pen.closePath()
    draw_poly(pen, [(415, 280), (515, 195), (405, 155)])
    register_glyph("translocation_symbol", [0xE92C], pen)

    # Glyph 14: SMP DNA Double Helix (U+1F9EC 🧬) — Monochrome 600 UPM grid-locked helix
    pen = TTGlyphPen(None)
    # Left & right sinusoidal double-helix ribbons + 4 Watson-Crick base-pair rungs
    pen.moveTo((140, 620))
    pen.qCurveTo((140, 480), (300, 350))
    pen.qCurveTo((460, 220), (460, 80))
    pen.lineTo((402, 80))
    pen.qCurveTo((402, 195), (255, 320))
    pen.qCurveTo((82, 465), (82, 620))
    pen.closePath()

    pen.moveTo((518, 620))
    pen.qCurveTo((518, 465), (345, 320))
    pen.qCurveTo((198, 195), (198, 80))
    pen.lineTo((140, 80))
    pen.qCurveTo((140, 220), (300, 350))
    pen.qCurveTo((460, 480), (460, 620))
    pen.closePath()

    for ry, lx, rx in ((555, 150, 450), (465, 190, 410), (235, 190, 410), (145, 150, 450)):
        draw_rect(pen, lx, ry - 18, rx, ry + 18)
    register_glyph("dna_double_helix", [0x1F9EC], pen)

    # -------------------------------------------------------------------------
    # 2. Column-Preserving 600 UPM Contextual Joiner Cells (`calt` Operators)
    # -------------------------------------------------------------------------
    bh2 = 26

    # `->` 2-cell directional strand arrow (seam at x=600)
    p_c = TTGlyphPen(None)
    draw_rect(p_c, 80, AXIS_HEIGHT - bh2, 600, AXIS_HEIGHT + bh2)
    register_glyph("genome_arrow_stem_l", [], p_c)

    p_c = TTGlyphPen(None)
    draw_rect(p_c, 0, AXIS_HEIGHT - bh2, 360, AXIS_HEIGHT + bh2)
    draw_poly(p_c, [(360, AXIS_HEIGHT - 130), (535, AXIS_HEIGHT), (360, AXIS_HEIGHT + 130)])
    register_glyph("genome_arrow_head_r", [], p_c)

    # `<-` 2-cell reverse strand arrow (seam at x=600)
    p_c = TTGlyphPen(None)
    draw_poly(p_c, [(240, AXIS_HEIGHT - 130), (65, AXIS_HEIGHT), (240, AXIS_HEIGHT + 130)])
    draw_rect(p_c, 240, AXIS_HEIGHT - bh2, 600, AXIS_HEIGHT + bh2)
    register_glyph("genome_arrow_head_l", [], p_c)

    p_c = TTGlyphPen(None)
    draw_rect(p_c, 0, AXIS_HEIGHT - bh2, 520, AXIS_HEIGHT + bh2)
    register_glyph("genome_arrow_stem_r", [], p_c)

    # `A==T` / `A==U` 2-cell Watson-Crick double hydrogen-bond bridge (1200 UPM)
    p_c = TTGlyphPen(None)
    draw_rect(p_c, 70, 392, 600, 438)
    draw_rect(p_c, 70, 266, 600, 312)
    register_glyph("genome_hbond2_l", [], p_c)

    p_c = TTGlyphPen(None)
    draw_rect(p_c, 0, 392, 530, 438)
    draw_rect(p_c, 0, 266, 530, 312)
    register_glyph("genome_hbond2_r", [], p_c)

    # `G===C` 3-cell Watson-Crick triple hydrogen-bond bridge (1800 UPM)
    p_c = TTGlyphPen(None)
    draw_rect(p_c, 70, 432, 600, 474)
    draw_rect(p_c, 70, 331, 600, 373)
    draw_rect(p_c, 70, 230, 600, 272)
    register_glyph("genome_hbond3_l", [], p_c)

    p_c = TTGlyphPen(None)
    draw_rect(p_c, 0, 432, 600, 474)
    draw_rect(p_c, 0, 331, 600, 373)
    draw_rect(p_c, 0, 230, 600, 272)
    register_glyph("genome_hbond3_m", [], p_c)

    p_c = TTGlyphPen(None)
    draw_rect(p_c, 0, 432, 530, 474)
    draw_rect(p_c, 0, 331, 530, 373)
    draw_rect(p_c, 0, 230, 530, 272)
    register_glyph("genome_hbond3_r", [], p_c)

    font.setGlyphOrder(glyph_order)

    # -------------------------------------------------------------------------
    # 3. Enforce Zero-Kerning GPOS & Merge `calt` + `dlig` Non-Destructively
    # -------------------------------------------------------------------------
    removed_kern = polish.strip_horizontal_gpos_kerning(font)
    polish.merge_gsub_features_from_fea(font, build_genome_fea(), drop_tags=("liga", "calt", "dlig"))

    # -------------------------------------------------------------------------
    # 4. Naming, Monospace Flags, OpenType 1.9 STAT/OS2/meta & W3C OTS Hygiene
    # -------------------------------------------------------------------------
    font["head"].fontRevision = 4.0
    family_name = "PocketGull Genome"
    ps_name = "PocketGull-Genome"
    version_str = "Version 4.000; The PocketGull Project Authors; OFL 1.1"
    copyright_str = "Copyright 2026 The PocketGull Project Authors (https://github.com/pocketgull-app/pocketgull-font)"

    name_table = font["name"]
    name_table.names = [n for n in name_table.names if n.nameID not in (0, 1, 2, 3, 4, 5, 6, 16, 17, 25)]
    for plat_id, enc_id, lang_id in ((3, 1, 0x409), (1, 0, 0)):
        name_table.setName(copyright_str, 0, plat_id, enc_id, lang_id)
        name_table.setName(family_name, 1, plat_id, enc_id, lang_id)
        name_table.setName("Regular", 2, plat_id, enc_id, lang_id)
        name_table.setName(f"4.000;PGUL;{ps_name}", 3, plat_id, enc_id, lang_id)
        name_table.setName(family_name, 4, plat_id, enc_id, lang_id)
        name_table.setName(version_str, 5, plat_id, enc_id, lang_id)
        name_table.setName(ps_name, 6, plat_id, enc_id, lang_id)

    font["post"].isFixedPitch = 1
    font["OS/2"].panose.bProportion = 9
    font["OS/2"].xAvgCharWidth = ADVANCE
    font["hhea"].advanceWidthMax = ADVANCE

    polish.fix_stat_table(font, OUT_TTF.name)
    polish.fix_os2_and_meta(font, OUT_TTF.name)

    TTF_DIR.mkdir(parents=True, exist_ok=True)
    WOFF2_DIR.mkdir(parents=True, exist_ok=True)

    polish.enforce_binary_hygiene(font, OUT_TTF)
    woff2_path = polish.recompress_woff2(OUT_TTF)

    shutil.copy2(OUT_TTF, ROOT_TTF)
    shutil.copy2(woff2_path, ROOT_WOFF2)
    synced = polish.sync_tracked_mirrors(OUT_TTF.name)

    print(
        f"[OK] {OUT_TTF.name} ({OUT_TTF.stat().st_size:,} B) + {woff2_path.name} ({woff2_path.stat().st_size:,} B) "
        f"| glyphs={len(glyph_order)} | stripped_kern={removed_kern} | mirrors={len(synced)}"
    )
    print("=" * 78)
    print("  [SUCCESS] PocketGull Genome v4.000 Zero-Kern 600 UPM Monospace compiled!")
    print("=" * 78)
    return OUT_TTF


if __name__ == "__main__":
    build_genome_font()
