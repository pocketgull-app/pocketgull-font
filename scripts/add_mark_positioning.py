#!/usr/bin/env python3
"""
PocketGull Mark Positioning & Script Enablement
===============================================
Adds shaping that PocketGull fonts were missing, using anchors computed from glyph outlines
(the same tested approach as add_arabic_shaping.py):

  latin   : `mark` + `mkmk` on DFLT/latn — combining accents (U+0300–036F) attach to Latin, Greek
            and Cyrillic bases (e.g. Navajo ą́ typed as ą + U+0301). Only for fonts with no `mark` yet.
  hebrew  : new `hebr` script — niqqud (vowel points, dagesh, shin/sin dots, holam) positioned.
  thai    : new `thai` script — above/below vowels and tone marks positioned; tone marks stack on
            above vowels; marks shift left on ascender consonants (ป ฝ ฟ ฬ).
  indic   : registers the OpenType script tags for Devanagari, Bengali, Gurmukhi, Gujarati, Oriya,
            Tamil, Telugu, Kannada, Malayalam, Sinhala and Myanmar so shapers run reordering (e.g. the
            i-matra ि is drawn BEFORE its consonant), plus `abvm`/`blwm` mark positioning.
            Conjuncts still show with a visible virama until conjunct glyphs are designed.

Only outlines' metadata tables (GSUB/GPOS/GDEF) change; glyf padding is forced to 2 bytes.
"""

from __future__ import annotations

import argparse
import importlib.util
import statistics
import sys
import unicodedata
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from fontTools.otlLib.builder import buildAnchor, buildLookup, buildMarkBasePosSubtable
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot

if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

_spec = importlib.util.spec_from_file_location("aas", Path(__file__).with_name("add_arabic_shaping.py"))
aas = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(aas)
add_script, feature_record, ensure_gpos = aas.add_script, aas.feature_record, aas.ensure_gpos

GAP = 45


# ----------------------------------------------------------------------------- geometry helpers
def pts_of(font: TTFont, g: str):
    gl = font["glyf"][g]
    if gl.numberOfContours == 0:
        return None
    co, _, _ = gl.getCoordinates(font["glyf"])
    return list(co) or None


def bbox(font: TTFont, g: str):
    gl = font["glyf"][g]
    return gl.xMin, gl.yMin, gl.xMax, gl.yMax


def region_center_x(pts, lo: float, hi: float) -> Optional[int]:
    xs = [p[0] for p in pts if lo <= p[1] <= hi]
    return int(round((min(xs) + max(xs)) / 2)) if xs else None


def mark_base_lookup(font, marks: Dict[str, Tuple[int, Tuple[int, int]]], bases: Dict[str, Dict[int, Tuple[int, int]]]):
    gm = font.getReverseGlyphMap()
    m = {g: (cls, buildAnchor(*xy)) for g, (cls, xy) in marks.items()}
    nclasses = 1 + max(c for c, _ in marks.values())
    b = {}
    for g, anchors in bases.items():
        rec = {c: buildAnchor(*anchors[c]) for c in range(nclasses) if c in anchors}
        if rec:
            b[g] = rec
    return buildLookup([buildMarkBasePosSubtable(m, b, gm)])


def mark_mark_lookup(font, mark1: Dict[str, Tuple[int, Tuple[int, int]]], mark2: Dict[str, Tuple[int, int]]):
    gm = font.getReverseGlyphMap()
    mb = buildMarkBasePosSubtable({g: (0, buildAnchor(*xy)) for g, (_, xy) in mark1.items()},
                                  {g: {0: buildAnchor(*xy)} for g, xy in mark2.items()}, gm)
    mm = ot.MarkMarkPos()
    mm.Format = 1
    mm.Mark1Coverage, mm.Mark2Coverage, mm.ClassCount, mm.Mark1Array = mb.MarkCoverage, mb.BaseCoverage, mb.ClassCount, mb.MarkArray
    arr = ot.Mark2Array()
    arr.Mark2Record = []
    for br in mb.BaseArray.BaseRecord:
        r = ot.Mark2Record()
        r.Mark2Anchor = br.BaseAnchor
        arr.Mark2Record.append(r)
    arr.Mark2Count = len(arr.Mark2Record)
    mm.Mark2Array = arr
    return buildLookup([mm])


def set_mark_class(font, glyphs):
    if "GDEF" not in font or font["GDEF"].table.GlyphClassDef is None:
        raise RuntimeError("font has no GDEF GlyphClassDef")
    cd = font["GDEF"].table.GlyphClassDef.classDefs
    for g in glyphs:
        cd[g] = 3


def append_lookups(table, lookups) -> List[int]:
    start = len(table.LookupList.Lookup)
    table.LookupList.Lookup += lookups
    table.LookupList.LookupCount = len(table.LookupList.Lookup)
    return list(range(start, start + len(lookups)))


def add_features_to_existing_scripts(table, records: List[ot.FeatureRecord], script_tags=("DFLT", "latn")) -> None:
    fl = table.FeatureList
    existing = list(fl.FeatureRecord)
    allrec = existing + records
    order = sorted(range(len(allrec)), key=lambda i: allrec[i].FeatureTag)
    remap = {old: new for new, old in enumerate(order)}
    fl.FeatureRecord = [allrec[i] for i in order]
    fl.FeatureCount = len(fl.FeatureRecord)
    new_idx = [remap[len(existing) + i] for i in range(len(records))]
    for sr in table.ScriptList.ScriptRecord:
        lss = ([sr.Script.DefaultLangSys] if sr.Script.DefaultLangSys else []) + [lr.LangSys for lr in sr.Script.LangSysRecord]
        for ls in lss:
            idx = [remap[i] for i in ls.FeatureIndex]
            if sr.ScriptTag in script_tags:
                idx += new_idx
            ls.FeatureIndex = sorted(idx)
            ls.FeatureCount = len(ls.FeatureIndex)
            if ls.ReqFeatureIndex != 0xFFFF:
                ls.ReqFeatureIndex = remap[ls.ReqFeatureIndex]


def has_script(table, tag) -> bool:
    return any(s.ScriptTag == tag for s in table.ScriptList.ScriptRecord)


def has_feature_in(table, feat, script_tags=("DFLT", "latn")) -> bool:
    for sr in table.ScriptList.ScriptRecord:
        if sr.ScriptTag not in script_tags:
            continue
        lss = ([sr.Script.DefaultLangSys] if sr.Script.DefaultLangSys else []) + [lr.LangSys for lr in sr.Script.LangSysRecord]
        for ls in lss:
            if any(table.FeatureList.FeatureRecord[i].FeatureTag == feat for i in ls.FeatureIndex):
                return True
    return False


def empty_gsub_script(font, tag) -> None:
    gsub = font["GSUB"].table
    if not has_script(gsub, tag):
        add_script(gsub, tag, [])


def register_gpos(gpos, tags, feats) -> None:
    """
    Register (feature_tag, lookup_index) pairs for script tags. If a script already has a feature with
    the same tag, the lookup is appended to that feature (shapers only read the FIRST feature per tag,
    so a duplicate record would be silently ignored).
    """
    existing = tuple(t for t in tags if has_script(gpos, t))
    missing = [t for t in tags if t not in existing]
    need_new = []
    for f, li in feats:
        appended = False
        for sr in gpos.ScriptList.ScriptRecord:
            if sr.ScriptTag not in existing:
                continue
            lss = ([sr.Script.DefaultLangSys] if sr.Script.DefaultLangSys else []) + [lr.LangSys for lr in sr.Script.LangSysRecord]
            for ls in lss:
                for i in ls.FeatureIndex:
                    rec = gpos.FeatureList.FeatureRecord[i]
                    if rec.FeatureTag == f:
                        if li not in rec.Feature.LookupListIndex:
                            rec.Feature.LookupListIndex = sorted(rec.Feature.LookupListIndex + [li])
                            rec.Feature.LookupCount = len(rec.Feature.LookupListIndex)
                        appended = True
                        break
        if existing and not appended:
            need_new.append((f, li))
    if need_new:
        add_features_to_existing_scripts(gpos, [feature_record(f, [li]) for f, li in need_new], script_tags=existing)
    for t in missing:
        add_script(gpos, t, [feature_record(f, [li]) for f, li in feats])


# ----------------------------------------------------------------------------- profiles
def profile_latin(font) -> Optional[str]:
    cmap = font.getBestCmap()
    gpos = ensure_gpos(font)
    if has_feature_in(gpos, "mark"):
        return None
    above, below, ogonek = {}, {}, {}
    for cp in range(0x0300, 0x0370):
        if cp not in cmap or font["glyf"][cmap[cp]].numberOfContours == 0:
            continue
        g = cmap[cp]
        x0, y0, x1, y1 = bbox(font, g)
        ccc = unicodedata.combining(chr(cp))
        cx = int(round((x0 + x1) / 2))
        if cp == 0x0328:
            ogonek[g] = (2, (x0, y1))
        elif ccc in (230, 232, 233, 234):
            above[g] = (0, (cx, y0))
        elif ccc in (220, 202):
            below[g] = (1, (cx, y1))
    marks = {**above, **below, **ogonek}
    if not marks:
        return None
    base_cps = list(range(0x0041, 0x005B)) + list(range(0x0061, 0x007B)) + list(range(0x00C0, 0x0250)) + \
        list(range(0x0370, 0x0400)) + list(range(0x0400, 0x0530)) + list(range(0x1E00, 0x1F00))
    bases = {}
    for cp in base_cps:
        if cp not in cmap or not unicodedata.category(chr(cp)).startswith("L"):
            continue
        g = cmap[cp]
        p = pts_of(font, g)
        if not p:
            continue
        x0, y0, x1, y1 = bbox(font, g)
        h = max(1, y1 - y0)
        tx = region_center_x(p, y1 - 0.3 * h, y1) or (x0 + x1) // 2
        bx = region_center_x(p, y0, y0 + 0.3 * h) or (x0 + x1) // 2
        bases[g] = {0: (tx, y1 + GAP), 1: (bx, y0 - 30), 2: (int(x1 - 0.12 * (x1 - x0)), y0)}
    mk2 = {g: (xy[0], bbox(font, g)[3] + 30) for g, (_, xy) in above.items()}
    set_mark_class(font, marks)
    idx = append_lookups(gpos, [mark_base_lookup(font, marks, bases), mark_mark_lookup(font, above, mk2)])
    add_features_to_existing_scripts(gpos, [feature_record("mark", [idx[0]]), feature_record("mkmk", [idx[1]])])
    return f"latin: {len(marks)} marks on {len(bases)} bases"


HEB_BELOW = [0x05B0, 0x05B1, 0x05B2, 0x05B3, 0x05B4, 0x05B5, 0x05B6, 0x05B7, 0x05B8, 0x05BB, 0x05BD, 0x05C7]
HEB_ABOVE = [0x05BF]
HEB_ABOVE_LEFT = [0x05B9, 0x05BA, 0x05C2]
HEB_ABOVE_RIGHT = [0x05C1]
HEB_CENTER = [0x05BC]


def profile_hebrew(font) -> Optional[str]:
    cmap = font.getBestCmap()
    gpos = ensure_gpos(font)
    if has_script(font["GSUB"].table, "hebr") or sum(1 for cp in range(0x05D0, 0x05EB) if cp in cmap) < 20:
        return None
    marks = {}
    for cls, cps in enumerate([HEB_BELOW, HEB_ABOVE, HEB_ABOVE_LEFT, HEB_ABOVE_RIGHT, HEB_CENTER]):
        for cp in cps:
            if cp in cmap and font["glyf"][cmap[cp]].numberOfContours != 0:
                g = cmap[cp]
                x0, y0, x1, y1 = bbox(font, g)
                cx, cy = int(round((x0 + x1) / 2)), int(round((y0 + y1) / 2))
                marks[g] = (cls, [(cx, y1), (cx, y0), (cx, y0), (cx, y0), (cx, cy)][cls])
    if not marks:
        return None
    bases = {}
    for cp in list(range(0x05D0, 0x05EB)) + [0x05F0, 0x05F1, 0x05F2]:
        if cp not in cmap or not pts_of(font, cmap[cp]):
            continue
        g = cmap[cp]
        x0, y0, x1, y1 = bbox(font, g)
        w = x1 - x0
        cx = int(round((x0 + x1) / 2))
        body_bottom = max(y0, 0)
        bases[g] = {0: (cx, body_bottom - 40), 1: (cx, y1 + GAP), 2: (int(x0 + 0.12 * w), y1 + GAP),
                    3: (int(x1 - 0.12 * w), y1 + GAP), 4: (cx, int(round((max(y0, 0) + y1) / 2)))}
    set_mark_class(font, marks)
    idx = append_lookups(gpos, [mark_base_lookup(font, marks, bases)])
    register_gpos(gpos, ("hebr",), [("mark", idx[0])])
    empty_gsub_script(font, "hebr")
    return f"hebrew: {len(marks)} points on {len(bases)} letters"


THAI_ABOVE_VOWELS = [0x0E31, 0x0E34, 0x0E35, 0x0E36, 0x0E37, 0x0E47, 0x0E4D, 0x0E4E]
THAI_TONES = [0x0E48, 0x0E49, 0x0E4A, 0x0E4B, 0x0E4C]
THAI_BELOW = [0x0E38, 0x0E39, 0x0E3A]
THAI_ASCENDERS = [0x0E1B, 0x0E1D, 0x0E1F, 0x0E2C]


def profile_thai(font) -> Optional[str]:
    cmap = font.getBestCmap()
    gpos = ensure_gpos(font)
    cons = [cp for cp in range(0x0E01, 0x0E2F) if cp in cmap and pts_of(font, cmap[cp])]
    if has_script(font["GSUB"].table, "thai") or len(cons) < 30:
        return None
    body_top = statistics.median(bbox(font, cmap[cp])[3] for cp in cons)
    body_bot = statistics.median(bbox(font, cmap[cp])[1] for cp in cons)
    body_h = body_top - body_bot
    marks, above_v = {}, {}
    for cps, cls in [(THAI_ABOVE_VOWELS + THAI_TONES, 0), (THAI_BELOW, 1)]:
        for cp in cps:
            if cp in cmap and font["glyf"][cmap[cp]].numberOfContours != 0:
                g = cmap[cp]
                x0, y0, x1, y1 = bbox(font, g)
                cx = int(round((x0 + x1) / 2))
                marks[g] = (cls, (cx, y0) if cls == 0 else (cx, y1))
                if cp in THAI_ABOVE_VOWELS:
                    above_v[g] = (cx, y1 + 25)
    avg_mark_w = statistics.mean(bbox(font, g)[2] - bbox(font, g)[0] for g, (c, _) in marks.items() if c == 0) if marks else 0
    bases = {}
    for cp in cons + [cp for cp in (0x0E30, 0x0E32, 0x0E33, 0x0E45) if cp in cmap]:
        g = cmap[cp]
        p = pts_of(font, g)
        if not p:
            continue
        x0, y0, x1, y1 = bbox(font, g)
        tx = region_center_x(p, body_top - 0.35 * body_h, body_top + 15) or (x0 + x1) // 2
        if cp in THAI_ASCENDERS:
            tx = int(x1 - (x1 - x0) * 0.32 - avg_mark_w * 0.55)  # keep marks clear of the ascender stroke
        bx = region_center_x(p, body_bot, body_bot + 0.3 * body_h) or (x0 + x1) // 2
        bases[g] = {0: (tx, int(body_top + 35)), 1: (bx, int(min(y0, body_bot) - 30))}
    tones = {cmap[cp]: marks[cmap[cp]] for cp in THAI_TONES if cp in cmap and cmap[cp] in marks}
    set_mark_class(font, marks)
    idx = append_lookups(gpos, [mark_base_lookup(font, marks, bases), mark_mark_lookup(font, tones, above_v)])
    register_gpos(gpos, ("thai",), [("mark", idx[0]), ("mkmk", idx[1])])
    empty_gsub_script(font, "thai")
    return f"thai: {len(marks)} marks on {len(bases)} bases"


def _letters(a: int, b: int) -> List[int]:
    return [cp for cp in range(a, b + 1) if unicodedata.category(chr(cp)) == "Lo"]


INDIC = {
    "deva": dict(tags=("dev2", "deva"), block=(0x0900, 0x097F), bases=_letters(0x0900, 0x097F)),
    "beng": dict(tags=("bng2", "beng"), block=(0x0980, 0x09FF), bases=_letters(0x0980, 0x09FF)),
    "guru": dict(tags=("gur2", "guru"), block=(0x0A00, 0x0A7F), bases=_letters(0x0A00, 0x0A7F)),
    "gujr": dict(tags=("gjr2", "gujr"), block=(0x0A80, 0x0AFF), bases=_letters(0x0A80, 0x0AFF)),
    "orya": dict(tags=("ory2", "orya"), block=(0x0B00, 0x0B7F), bases=_letters(0x0B00, 0x0B7F)),
    "taml": dict(tags=("tml2", "taml"), block=(0x0B80, 0x0BFF), bases=_letters(0x0B80, 0x0BFF)),
    "telu": dict(tags=("tel2", "telu"), block=(0x0C00, 0x0C7F), bases=_letters(0x0C00, 0x0C7F)),
    "knda": dict(tags=("knd2", "knda"), block=(0x0C80, 0x0CFF), bases=_letters(0x0C80, 0x0CFF)),
    "mlym": dict(tags=("mlm2", "mlym"), block=(0x0D00, 0x0D7F), bases=_letters(0x0D00, 0x0D7F)),
    "sinh": dict(tags=("sinh",), block=(0x0D80, 0x0DFF), bases=_letters(0x0D80, 0x0DFF)),
    "mymr": dict(tags=("mym2", "mymr"), block=(0x1000, 0x109F), bases=_letters(0x1000, 0x109F)),
}


def profile_indic(font, key) -> Optional[str]:
    spec = INDIC[key]
    cmap = font.getBestCmap()
    gpos = ensure_gpos(font)
    gsub = font["GSUB"].table
    if any(has_script(gsub, t) for t in spec["tags"]):
        return None
    if sum(1 for cp in spec["bases"] if cp in cmap) < 20:
        return None  # font doesn't actually contain this script
    a, b = spec["block"]
    marks = {}
    for cp in range(a, b + 1):
        if cp not in cmap or unicodedata.category(chr(cp)) != "Mn":
            continue
        g = cmap[cp]
        if font["glyf"][g].numberOfContours == 0 or font["hmtx"][g][0] != 0:
            continue
        x0, y0, x1, y1 = bbox(font, g)
        cx = int(round((x0 + x1) / 2))
        if y0 >= 250:
            marks[g] = (0, (cx, y0))
        elif y1 <= 150:
            marks[g] = (1, (cx, y1))
    bases = {}
    for cp in spec["bases"]:
        if cp not in cmap or not pts_of(font, cmap[cp]):
            continue
        g = cmap[cp]
        p = pts_of(font, g)
        x0, y0, x1, y1 = bbox(font, g)
        h = max(1, y1 - y0)
        tx = region_center_x(p, y1 - 0.25 * h, y1) or (x0 + x1) // 2
        bx = region_center_x(p, y0, y0 + 0.3 * h) or (x0 + x1) // 2
        bases[g] = {0: (tx, y1 + 30), 1: (bx, y0 - 30)}
    for t in spec["tags"]:
        empty_gsub_script(font, t)
    if not marks:
        return f"{key}: Indic shaping enabled (no positionable marks)"
    above = {g: v for g, v in marks.items() if v[0] == 0}
    below = {g: (0, v[1]) for g, v in marks.items() if v[0] == 1}
    lks = []
    if above:
        lks.append(mark_base_lookup(font, above, {g: {0: v[0]} for g, v in bases.items()}))
    if below:
        lks.append(mark_base_lookup(font, below, {g: {0: v[1]} for g, v in bases.items()}))
    idx = append_lookups(gpos, lks)
    feats = []
    i = 0
    if above:
        feats.append(("abvm", idx[i])); i += 1
    if below:
        feats.append(("blwm", idx[i]))
    set_mark_class(font, marks)
    register_gpos(gpos, spec["tags"], feats)
    return f"{key}: reordering enabled, {len(marks)} marks on {len(bases)} bases"


PROFILES = {
    "latin": profile_latin,
    "hebrew": profile_hebrew,
    "thai": profile_thai,
    **{k: (lambda f, _k=k: profile_indic(f, _k)) for k in INDIC},
}


def process(src: Path, dst: Path, profiles: List[str]) -> List[str]:
    font = TTFont(str(src))
    notes = []
    for p in profiles:
        r = PROFILES[p](font)
        if r:
            notes.append(r)
    if notes:
        font["glyf"].padding = 2
        dst.parent.mkdir(parents=True, exist_ok=True)
        font.save(str(dst))
    return notes


def main() -> None:
    ap = argparse.ArgumentParser(description="Add mark positioning / script enablement to PocketGull fonts")
    ap.add_argument("fonts", nargs="+", type=Path)
    ap.add_argument("--profiles", default="latin,hebrew,thai," + ",".join(INDIC))
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()
    profs = [p.strip() for p in args.profiles.split(",") if p.strip()]
    for src in args.fonts:
        notes = process(src, args.out_dir / src.name, profs)
        print(f"  {'✓' if notes else '·'} {src.name}: " + ("; ".join(notes) if notes else "nothing to add"))


if __name__ == "__main__":
    main()
