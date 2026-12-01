#!/usr/bin/env python3
"""
PocketGull Arabic Shaping — joining forms, lam-alef ligatures, vowel-mark positioning
=====================================================================================
Adds a proper OpenType `arab` script to fonts that already contain Arabic Presentation
Forms (U+FB50–U+FDFF, U+FE70–U+FEFF) but have no Arabic shaping rules:

  GSUB (arab):
    isol / fina / medi / init : base letter -> positional presentation-form glyph
                                (mapping derived from Unicode decompositions, not hand-typed)
    rlig                      : lam + alef ligatures (لا لأ لإ لآ), isolated and final,
                                with IgnoreMarks so a vowel between lam and alef doesn't block it
  GPOS (arab):
    mark : vowel marks (harakat, tanwin, shadda, sukun, superscript alef, hamza/madda marks)
           attach above/below each base via anchors computed from the glyph outlines
    mkmk : marks stack on shadda / hamza-above (e.g. shadda + fatha)

Without this, Windows DirectWrite (and any non-HarfBuzz renderer) shows disconnected letters.

Scope:
  - Only fonts that already include the presentation-form glyphs. Fonts without positional
    glyphs (e.g. PocketGull-VF) need new letterforms designed first; this script refuses them.
  - Anchors are static (default master) in variable fonts.
  - Outlines are unchanged, but saving recompiles glyf/loca, so 2-byte padding is forced
    explicitly (loca[i] % 2 == 0) for W3C OTS / DirectWrite.
"""

from __future__ import annotations

import argparse
import sys
import unicodedata
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from fontTools.otlLib.builder import (
    buildAnchor,
    buildLigatureSubstSubtable,
    buildLookup,
    buildMarkBasePosSubtable,
    buildSingleSubstSubtable,
)
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot

if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

FORM_FEATURES = [("isol", "<isolated>"), ("fina", "<final>"), ("medi", "<medial>"), ("init", "<initial>")]

# Arabic combining marks handled by GPOS. Below-marks attach to the bottom anchor.
ABOVE_MARKS = [0x064B, 0x064C, 0x064E, 0x064F, 0x0651, 0x0652, 0x0653, 0x0654, 0x0670]
BELOW_MARKS = [0x064D, 0x0650, 0x0655, 0x0656]
MARK2_BASES = [0x0651, 0x0654]  # marks that other above-marks can stack on

GAP_ABOVE = 50   # clearance between base ink and an above mark
GAP_BELOW = 40   # clearance between base ink and a below mark
GAP_STACK = 25   # clearance when stacking on shadda / hamza


def presentation_maps(cmap: Dict[int, str]) -> Tuple[Dict[str, Dict[str, str]], Dict[Tuple[str, str], str]]:
    """
    Returns:
      forms[feature] = {base_glyph: presentation_glyph}
      ligas[(lam_form, alef_form)] = lam-alef ligature glyph   (keys are POSITIONAL glyphs,
                                    since rlig runs after the joining features)
    """
    forms: Dict[str, Dict[str, str]] = {tag: {} for tag, _ in FORM_FEATURES}
    # positional lookup by (form_tag, base codepoint) -> presentation codepoint
    pos_cp: Dict[Tuple[str, int], int] = {}
    lam_alef: List[Tuple[str, int, int]] = []  # (form_tag, alef_cp, ligature_cp)

    for cp in list(range(0xFB50, 0xFE00)) + list(range(0xFE70, 0xFF00)):
        if cp not in cmap:
            continue
        dec = unicodedata.decomposition(chr(cp)).split()
        if len(dec) < 2:
            continue
        tag = {d: t for t, d in FORM_FEATURES}.get(dec[0])
        if tag is None:
            continue
        parts = [int(x, 16) for x in dec[1:]]
        if len(parts) == 1:
            base = parts[0]
            if base in cmap and 0x0600 <= base <= 0x06FF:
                # Keep the first mapping if Unicode has duplicates for the same base/form
                forms[tag].setdefault(cmap[base], cmap[cp])
                pos_cp.setdefault((tag, base), cp)
        elif len(parts) == 2 and parts[0] == 0x0644 and parts[1] in (0x0622, 0x0623, 0x0625, 0x0627):
            lam_alef.append((tag, parts[1], cp))

    ligas: Dict[Tuple[str, str], str] = {}
    for tag, alef_cp, lig_cp in lam_alef:
        # Isolated lam-alef = lam(init) + alef(fina); final lam-alef = lam(medi) + alef(fina)
        lam_tag = {"isol": "init", "fina": "medi"}.get(tag)
        if lam_tag is None:
            continue
        lam_g = cmap.get(pos_cp.get((lam_tag, 0x0644), -1))
        alef_g = cmap.get(pos_cp.get(("fina", alef_cp), -1))
        if lam_g and alef_g:
            ligas[(lam_g, alef_g)] = cmap[lig_cp]
    return forms, ligas


def glyph_anchors(font: TTFont, gname: str) -> Optional[Tuple[Tuple[int, int], Tuple[int, int]]]:
    """
    Top/bottom anchors from the outline: x = centre of the ink in the top (or bottom) 35% of
    the glyph, so marks sit over the letter's body rather than over its joining stroke.
    """
    glyf = font["glyf"]
    g = glyf[gname]
    if g.numberOfContours == 0:
        return None
    coords, _, _ = g.getCoordinates(glyf)
    pts = list(coords)
    if not pts:
        return None
    ymin = min(p[1] for p in pts)
    ymax = max(p[1] for p in pts)
    h = max(1, ymax - ymin)
    top = [p[0] for p in pts if p[1] >= ymax - 0.35 * h]
    bot = [p[0] for p in pts if p[1] <= ymin + 0.35 * h]
    tx = int(round((min(top) + max(top)) / 2))
    bx = int(round((min(bot) + max(bot)) / 2))
    return (tx, int(ymax + GAP_ABOVE)), (bx, int(ymin - GAP_BELOW))


def mark_anchor(font: TTFont, gname: str, above: bool) -> Tuple[int, int]:
    g = font["glyf"][gname]
    x = int(round((g.xMin + g.xMax) / 2))
    return (x, g.yMin) if above else (x, g.yMax)


def add_script(table, script_tag: str, feature_records: List[ot.FeatureRecord]) -> None:
    """Appends feature records (sorted into FeatureList) and a new script with them as default LangSys."""
    fl = table.FeatureList
    existing = list(fl.FeatureRecord)
    allrec = existing + feature_records
    order = sorted(range(len(allrec)), key=lambda i: allrec[i].FeatureTag)
    remap = {old: new for new, old in enumerate(order)}
    fl.FeatureRecord = [allrec[i] for i in order]
    fl.FeatureCount = len(fl.FeatureRecord)

    for sr in table.ScriptList.ScriptRecord:
        ls_all = ([sr.Script.DefaultLangSys] if sr.Script.DefaultLangSys else []) + [lr.LangSys for lr in sr.Script.LangSysRecord]
        for ls in ls_all:
            ls.FeatureIndex = sorted(remap[i] for i in ls.FeatureIndex)
            ls.FeatureCount = len(ls.FeatureIndex)
            if ls.ReqFeatureIndex != 0xFFFF:
                ls.ReqFeatureIndex = remap[ls.ReqFeatureIndex]

    if any(sr.ScriptTag == script_tag for sr in table.ScriptList.ScriptRecord):
        raise RuntimeError(f"Script {script_tag} already present")
    ls = ot.LangSys()
    ls.LookupOrder = None
    ls.ReqFeatureIndex = 0xFFFF
    ls.FeatureIndex = sorted(remap[len(existing) + i] for i in range(len(feature_records)))
    ls.FeatureCount = len(ls.FeatureIndex)
    script = ot.Script()
    script.DefaultLangSys = ls
    script.LangSysRecord = []
    script.LangSysCount = 0
    sr = ot.ScriptRecord()
    sr.ScriptTag = script_tag
    sr.Script = script
    table.ScriptList.ScriptRecord = sorted(table.ScriptList.ScriptRecord + [sr], key=lambda s: s.ScriptTag)
    table.ScriptList.ScriptCount = len(table.ScriptList.ScriptRecord)


def feature_record(tag: str, lookup_indices: List[int]) -> ot.FeatureRecord:
    feat = ot.Feature()
    feat.FeatureParams = None
    feat.LookupListIndex = lookup_indices
    feat.LookupCount = len(lookup_indices)
    fr = ot.FeatureRecord()
    fr.FeatureTag = tag
    fr.Feature = feat
    return fr


def ensure_gpos(font: TTFont):
    if "GPOS" not in font:
        from fontTools.ttLib import newTable
        t = newTable("GPOS")
        t.table = ot.GPOS()
        t.table.Version = 0x00010000
        t.table.ScriptList = ot.ScriptList(); t.table.ScriptList.ScriptRecord = []; t.table.ScriptList.ScriptCount = 0
        t.table.FeatureList = ot.FeatureList(); t.table.FeatureList.FeatureRecord = []; t.table.FeatureList.FeatureCount = 0
        t.table.LookupList = ot.LookupList(); t.table.LookupList.Lookup = []; t.table.LookupList.LookupCount = 0
        font["GPOS"] = t
    return font["GPOS"].table


def add_arabic_shaping(src: Path, dst: Path) -> Dict[str, int]:
    font = TTFont(str(src))
    cmap = font.getBestCmap()
    glyph_map = font.getReverseGlyphMap()

    forms, ligas = presentation_maps(cmap)
    n_forms = sum(len(v) for v in forms.values())
    if len(forms["init"]) < 20 or len(forms["fina"]) < 30:
        raise RuntimeError(f"{src.name}: missing Arabic presentation forms; positional glyphs must be designed first")

    # ---------------- GSUB ----------------
    gsub = font["GSUB"].table
    base_idx = len(gsub.LookupList.Lookup)
    new_lookups, new_feats = [], []
    for i, (tag, _) in enumerate(FORM_FEATURES):
        new_lookups.append(buildLookup([buildSingleSubstSubtable(forms[tag])]))
        new_feats.append(feature_record(tag, [base_idx + i]))
    lig_map = {(a, b): lig for (a, b), lig in ligas.items()}
    new_lookups.append(buildLookup([buildLigatureSubstSubtable(lig_map)], flags=0x0008))  # IgnoreMarks
    new_feats.append(feature_record("rlig", [base_idx + len(FORM_FEATURES)]))
    gsub.LookupList.Lookup += new_lookups
    gsub.LookupList.LookupCount = len(gsub.LookupList.Lookup)
    add_script(gsub, "arab", new_feats)

    # ---------------- GDEF: marks are class 3 ----------------
    gdef = font["GDEF"].table
    gc = gdef.GlyphClassDef.classDefs
    marks_above = [cmap[cp] for cp in ABOVE_MARKS if cp in cmap]
    marks_below = [cmap[cp] for cp in BELOW_MARKS if cp in cmap]
    for g in marks_above + marks_below:
        gc[g] = 3

    # ---------------- GPOS: mark & mkmk ----------------
    bases = set()
    for cp in range(0x0620, 0x064B):
        if cp in cmap:
            bases.add(cmap[cp])
    for cp in list(range(0x0671, 0x06D4)) + [0x0640]:
        if cp in cmap and unicodedata.category(chr(cp)) == "Lo" or cp == 0x0640:
            if cp in cmap:
                bases.add(cmap[cp])
    for m in forms.values():
        bases.update(m.values())
    bases.update(ligas.values())

    marks = {g: (0, buildAnchor(*mark_anchor(font, g, True))) for g in marks_above}
    marks.update({g: (1, buildAnchor(*mark_anchor(font, g, False))) for g in marks_below})

    base_recs = {}
    for g in sorted(bases, key=lambda n: glyph_map[n]):
        anc = glyph_anchors(font, g)
        if anc is None:
            continue
        (tx, ty), (bx, by) = anc
        base_recs[g] = {0: buildAnchor(tx, ty), 1: buildAnchor(bx, by)}

    gpos = ensure_gpos(font)
    gbase = len(gpos.LookupList.Lookup)
    mark_lookup = buildLookup([buildMarkBasePosSubtable(marks, base_recs, glyph_map)])

    # mkmk: above-marks stack on shadda / hamza-above
    mk1 = {g: (0, buildAnchor(*mark_anchor(font, g, True))) for g in marks_above}
    mk2 = {}
    for cp in MARK2_BASES:
        if cp in cmap:
            g = font["glyf"][cmap[cp]]
            mk2[cmap[cp]] = {0: buildAnchor(int(round((g.xMin + g.xMax) / 2)), g.yMax + GAP_STACK)}
    mb = buildMarkBasePosSubtable(mk1, mk2, glyph_map)
    mm = ot.MarkMarkPos()
    mm.Format = 1
    mm.Mark1Coverage = mb.MarkCoverage
    mm.Mark2Coverage = mb.BaseCoverage
    mm.ClassCount = mb.ClassCount
    mm.Mark1Array = mb.MarkArray
    m2a = ot.Mark2Array()
    m2a.Mark2Record = []
    for br in mb.BaseArray.BaseRecord:
        r = ot.Mark2Record()
        r.Mark2Anchor = br.BaseAnchor
        m2a.Mark2Record.append(r)
    m2a.Mark2Count = len(m2a.Mark2Record)
    mm.Mark2Array = m2a
    mkmk_lookup = buildLookup([mm])

    gpos.LookupList.Lookup += [mark_lookup, mkmk_lookup]
    gpos.LookupList.LookupCount = len(gpos.LookupList.Lookup)
    add_script(gpos, "arab", [feature_record("mark", [gbase]), feature_record("mkmk", [gbase + 1])])

    dst.parent.mkdir(parents=True, exist_ok=True)
    font["glyf"].padding = 2  # TrueType 2-byte word alignment (loca[i] % 2 == 0)
    font.save(str(dst))
    return {"forms": n_forms, "lam_alef": len(ligas), "marks": len(marks), "bases": len(base_recs)}


def main() -> None:
    ap = argparse.ArgumentParser(description="Add Arabic joining, lam-alef and mark positioning to PocketGull fonts")
    ap.add_argument("fonts", nargs="+", type=Path)
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()
    for src in args.fonts:
        try:
            r = add_arabic_shaping(src, args.out_dir / src.name)
            print(f"  ✓ {src.name}: {r['forms']} positional forms, {r['lam_alef']} lam-alef ligatures, "
                  f"{r['marks']} marks on {r['bases']} bases")
        except RuntimeError as e:
            print(f"  ✗ {e}")


if __name__ == "__main__":
    main()
