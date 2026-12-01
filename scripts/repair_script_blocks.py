#!/usr/bin/env python3
"""
PocketGull Script-Block Repair — replace wrong or broken glyphs with correct sibling outlines
=============================================================================================
A visual sweep (each block rendered next to a Windows reference font) found:

  1. Wrong letters: in Regular, Fineliner, Math, Slab-Regular and Soft-Regular, the Thai, Lao,
     Tibetan, Myanmar (+Ext-A/B) and Khmer (+Symbols) codepoints hold Bengali/Devanagari/Kannada-like
     outlines. A Thai reader would see Bengali letters.
  2. Broken Canadian Syllabics in Chem, Lab, Learn, Music, Press and the VF: shrunken shapes and
     missing final-position marks.

Each affected glyph is replaced by the correct outline from a sibling font that already renders the
block properly (same glyph names, same 1000 UPM). Composite donors are decomposed. GDEF glyph classes
are copied from the donor. Static targets only change those glyphs and their advance widths.

Variable font target (VF Syllabics): outlines come from Regular (default, wght 400) with a real
weight variation built from Black (wght 900) for point-compatible glyphs; other glyphs become static.
HVAR is rebuilt from gvar afterwards. glyf padding is forced to 2 bytes (loca[i] % 2 == 0).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.TupleVariation import TupleVariation

if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

TTF = Path(__file__).resolve().parent.parent / "fonts" / "ttf"

MISASSIGNED = [(0x0E00, 0x0E7F), (0x0E80, 0x0EFF), (0x0F00, 0x0FFF), (0x1000, 0x109F),
               (0x1780, 0x17FF), (0x19E0, 0x19FF), (0xA9E0, 0xA9FF), (0xAA60, 0xAA7F)]
SYLLABICS = [(0x1400, 0x167F), (0x18B0, 0x18FF)]

# (target, donor, ranges, weight_master_for_vf)
JOBS: List[Tuple[str, str, List[Tuple[int, int]], Optional[str]]] = [
    ("PocketGull-Regular", "PocketGull-VF", MISASSIGNED, None),
    ("PocketGull-Fineliner", "PocketGull-VF", MISASSIGNED, None),
    ("PocketGull-Math", "PocketGull-VF", MISASSIGNED, None),
    ("PocketGull-Soft-Regular", "PocketGull-VF", MISASSIGNED, None),
    ("PocketGull-Slab-Regular", "PocketGull-Serif-Regular", MISASSIGNED, None),
    ("PocketGull-Chem", "PocketGull-Regular", SYLLABICS, None),
    ("PocketGull-Lab", "PocketGull-Regular", SYLLABICS, None),
    ("PocketGull-Learn", "PocketGull-Regular", SYLLABICS, None),
    ("PocketGull-Music", "PocketGull-Regular", SYLLABICS, None),
    ("PocketGull-Press", "PocketGull-Regular", SYLLABICS, None),
    ("PocketGull-VF", "PocketGull-Regular", SYLLABICS, "PocketGull-Black"),
]


def donor_glyph(donor: TTFont, gname: str):
    """Decomposed, self-contained TrueType glyph from the donor's default outlines."""
    gs = donor.getGlyphSet()
    pen = TTGlyphPen(gs)
    gs[gname].draw(pen)
    g = pen.glyph()
    return g


def structure(font: TTFont, gname: str):
    g = font["glyf"][gname]
    if g.numberOfContours <= 0:
        return None
    _, ends, flags = g.getCoordinates(font["glyf"])
    return tuple(ends), tuple(f & 1 for f in flags)


def repair(target_name: str, donor_name: str, ranges, weight_master: Optional[str], out_dir: Path) -> Dict[str, int]:
    tgt = TTFont(str(TTF / f"{target_name}.ttf"))
    don = TTFont(str(TTF / f"{donor_name}.ttf"))
    tc, dc = tgt.getBestCmap(), don.getBestCmap()
    tglyf, thmtx = tgt["glyf"], tgt["hmtx"]
    gdef_t = tgt["GDEF"].table.GlyphClassDef.classDefs if "GDEF" in tgt and tgt["GDEF"].table.GlyphClassDef else None
    gdef_d = don["GDEF"].table.GlyphClassDef.classDefs if "GDEF" in don and don["GDEF"].table.GlyphClassDef else {}

    is_vf = "gvar" in tgt
    master = TTFont(str(TTF / f"{weight_master}.ttf")) if weight_master else None
    mc = master.getBestCmap() if master else {}

    replaced = varied = 0
    for a, b in ranges:
        for cp in range(a, b + 1):
            if cp not in tc or cp not in dc:
                continue
            tname, dname = tc[cp], dc[cp]
            if is_vf:
                # Drop stale deltas BEFORE the outline changes (lazy gvar decodes against current points)
                tgt["gvar"].variations.pop(tname, None)
            newg = donor_glyph(don, dname)
            tglyf[tname] = newg
            newg.recalcBounds(tglyf)
            adv = don["hmtx"][dname][0]
            thmtx[tname] = (adv, newg.xMin if newg.numberOfContours else 0)
            if gdef_t is not None and dname in gdef_d:
                gdef_t[tname] = gdef_d[dname]
            replaced += 1

            if is_vf:
                if master and cp in mc and structure(don, dname) and structure(don, dname) == structure(master, mc[cp]):
                    dco, _, _ = don["glyf"][dname].getCoordinates(don["glyf"])
                    mco, _, _ = master["glyf"][mc[cp]].getCoordinates(master["glyf"])
                    deltas = [(int(round(m[0] - d[0])), int(round(m[1] - d[1]))) for d, m in zip(dco, mco)]
                    adv_m = master["hmtx"][mc[cp]][0]
                    deltas += [(0, 0), (adv_m - adv, 0), (0, 0), (0, 0)]  # phantom points
                    tgt["gvar"].variations[tname] = [TupleVariation({"wght": (0.0, 1.0, 1.0)}, deltas)]
                    varied += 1
                else:
                    tgt["gvar"].variations[tname] = []

    if is_vf and "HVAR" in tgt:
        from fontTools.varLib import hvar
        del tgt["HVAR"]
        builder = getattr(hvar, "add_HVAR", None)
        if builder is None:
            raise RuntimeError("fontTools.varLib.hvar.add_HVAR not available")
        builder(tgt)

    tgt["glyf"].padding = 2
    out_dir.mkdir(parents=True, exist_ok=True)
    tgt.save(str(out_dir / f"{target_name}.ttf"))
    return {"replaced": replaced, "varied": varied}


def main() -> None:
    ap = argparse.ArgumentParser(description="Repair wrong/broken script blocks from sibling fonts")
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()
    for target, donor, ranges, wm in JOBS:
        r = repair(target, donor, ranges, wm, args.out_dir)
        extra = f", {r['varied']} with weight variation" if wm else ""
        print(f"  ✓ {target}: {r['replaced']} glyphs from {donor}{extra}")


if __name__ == "__main__":
    main()
