#!/usr/bin/env python3
"""
PocketGull × Noto script merge — native conjunct shaping from Noto (SIL OFL 1.1)
=================================================================================
PocketGull's Indic glyphs are already derived from Google Noto Sans (same bounding boxes and advances),
but the conjunct machinery (half-forms, conjunct ligatures, reph, below-forms) was never carried over,
so clusters like क्ष showed a visible virama.

This tool imports a script COMPLETELY from a Noto font:
  1. Subsets Noto to the script (glyph closure through GSUB), keeping only that script's layout.
  2. Adds Noto's glyphs to the PocketGull font under a prefix (e.g. `nd.ka-deva`) and maps the script's
     codepoints to them. Old PocketGull glyphs for the script become unreferenced.
  3. Appends Noto's GSUB/GPOS lookups (contextual lookup references re-indexed), replaces the script's
     OpenType script records with Noto's (incl. language systems such as MAR/NEP/SAN), and merges GDEF
     glyph classes and mark-filtering sets.
  4. Forces 2-byte glyf padding.

Attribution: Noto is Copyright The Noto Project Authors, SIL OFL 1.1. Its copyright notice must be kept
with any font that contains these glyphs.
"""

from __future__ import annotations

import argparse
import copy
import importlib.util
import sys
from pathlib import Path
from typing import Dict, List

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot

if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

_spec = importlib.util.spec_from_file_location("aas", Path(__file__).with_name("add_arabic_shaping.py"))
aas = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(aas)

SCRIPTS = {
    "deva": dict(tags=["dev2", "deva"], prefix="nd.",
                 ranges=[(0x0900, 0x097F), (0xA8E0, 0xA8FF), (0x1CD0, 0x1CFF)]),
    "beng": dict(tags=["bng2", "beng"], prefix="nb.",
                 ranges=[(0x0980, 0x09FF)]),
    "gujr": dict(tags=["gjr2", "gujr"], prefix="ng.",
                 ranges=[(0x0A80, 0x0AFF)]),
    "guru": dict(tags=["gur2", "guru"], prefix="np.",
                 ranges=[(0x0A00, 0x0A7F)]),
    "taml": dict(tags=["tml2", "taml"], prefix="nt.",
                 ranges=[(0x0B80, 0x0BFF)]),
    "telu": dict(tags=["tel2", "telu"], prefix="ne.",
                 ranges=[(0x0C00, 0x0C7F)]),
    "knda": dict(tags=["knd2", "knda"], prefix="nk.",
                 ranges=[(0x0C80, 0x0CFF)]),
    "mlym": dict(tags=["mlm2", "mlym"], prefix="nm.",
                 ranges=[(0x0D00, 0x0D7F)]),
    "orya": dict(tags=["ory2", "orya"], prefix="no.",
                 ranges=[(0x0B00, 0x0B7F)]),
    "sinh": dict(tags=["sinh"], prefix="ns.",
                 ranges=[(0x0D80, 0x0DFF)]),
    "khmr": dict(tags=["khmr"], prefix="nkh.",
                 ranges=[(0x1780, 0x17FF), (0x19E0, 0x19FF)]),
    "mymr": dict(tags=["mym2", "mymr"], prefix="nmy.",
                 ranges=[(0x1000, 0x109F), (0xAA60, 0xAA7F), (0xA9E0, 0xA9FF)]),
    "thai": dict(tags=["thai"], prefix="nth.",
                 ranges=[(0x0E00, 0x0E7F)]),
    "tibt": dict(tags=["tibt"], prefix="ntb.",
                 ranges=[(0x0F00, 0x0FFF)]),
    "laoo": dict(tags=["lao "], prefix="nlo.",
                 ranges=[(0x0E80, 0x0EFF)]),
    "syrc": dict(tags=["syrc"], prefix="nsy.",
                 ranges=[(0x0700, 0x074F), (0x0860, 0x086F)]),
    "adlm": dict(tags=["adlm"], prefix="nad.",
                 ranges=[(0x1E900, 0x1E95F)]),
}
SHARED = [0x25CC, 0x200C, 0x200D]  # needed by the shaper; PocketGull keeps its own cmap entries


def subset_noto(noto_path: Path, ranges, tags, out: Path) -> None:
    f = TTFont(str(noto_path))
    opts = subset.Options()
    opts.layout_features = ["*"]
    opts.layout_scripts = tags
    opts.glyph_names = True
    opts.notdef_outline = False
    opts.name_IDs = []
    opts.hinting = False
    opts.drop_tables += ["STAT", "gasp", "prep"]
    unis = [cp for a, b in ranges for cp in range(a, b + 1)] + SHARED
    s = subset.Subsetter(opts)
    s.populate(unicodes=unis)
    s.subset(f)
    f.save(str(out))


def load_renamed(path: Path, prefix: str, shared_alias: Dict[str, str] | None = None) -> TTFont:
    """Load a font with every glyph renamed BEFORE any table is decompiled, so all tables use new names."""
    alias = shared_alias or {}
    order = TTFont(str(path)).getGlyphOrder()
    f = TTFont(str(path))
    f.setGlyphOrder([g if g == ".notdef" else alias.get(g, prefix + g) for g in order])
    return f


def remap_lookup_refs(obj, offset: int, seen=None) -> None:
    """Re-index nested (Subst|Pos)LookupRecord.LookupListIndex values anywhere inside a lookup."""
    if seen is None:
        seen = set()
    if id(obj) in seen:
        return
    seen.add(id(obj))
    if isinstance(obj, (ot.SubstLookupRecord, ot.PosLookupRecord)):
        obj.LookupListIndex += offset
        return
    if isinstance(obj, list):
        for x in obj:
            remap_lookup_refs(x, offset, seen)
    elif hasattr(obj, "__dict__"):
        for v in vars(obj).values():
            if isinstance(v, (list, ot.BaseTable)) or hasattr(v, "__dict__"):
                remap_lookup_refs(v, offset, seen)


def drop_scripts(table, tags) -> None:
    table.ScriptList.ScriptRecord = [s for s in table.ScriptList.ScriptRecord if s.ScriptTag not in tags]
    table.ScriptList.ScriptCount = len(table.ScriptList.ScriptRecord)


def import_layout(dst_tt: TTFont, src_tt: TTFont, tag: str, script_tags: List[str], mfs_offset: int, mac_offset: int = 0) -> Dict[str, int]:
    if tag not in src_tt:
        return {"lookups": 0, "features": 0}
    src = src_tt[tag].table
    dst = (dst_tt[tag].table if tag in dst_tt else aas.ensure_gpos(dst_tt))
    offset = len(dst.LookupList.Lookup)

    new_lookups = []
    for lk in src.LookupList.Lookup:
        lk2 = copy.deepcopy(lk)
        remap_lookup_refs(lk2, offset)
        if lk2.LookupFlag & 0x0010:  # UseMarkFilteringSet
            lk2.MarkFilteringSet += mfs_offset
        if mac_offset and (lk2.LookupFlag & 0xFF00):
            mac = ((lk2.LookupFlag >> 8) & 0xFF) + mac_offset
            if mac > 255:
                raise RuntimeError(f"MarkAttachClass overflow: {mac}")
            lk2.LookupFlag = (lk2.LookupFlag & 0x00FF) | (mac << 8)
        new_lookups.append(lk2)

    # Features referenced by the imported scripts
    used = sorted({i for sr in src.ScriptList.ScriptRecord if sr.ScriptTag in script_tags
                   for ls in ([sr.Script.DefaultLangSys] if sr.Script.DefaultLangSys else []) + [l.LangSys for l in sr.Script.LangSysRecord]
                   for i in ls.FeatureIndex})
    feat_copies = {}
    for i in used:
        fr = copy.deepcopy(src.FeatureList.FeatureRecord[i])
        fr.Feature.LookupListIndex = [x + offset for x in fr.Feature.LookupListIndex]
        fr.Feature.LookupCount = len(fr.Feature.LookupListIndex)
        feat_copies[i] = fr

    drop_scripts(dst, script_tags)
    dst.LookupList.Lookup += new_lookups
    dst.LookupList.LookupCount = len(dst.LookupList.Lookup)

    # Append features, re-sort FeatureList, remap existing LangSys indices
    fl = dst.FeatureList
    existing = list(fl.FeatureRecord)
    added = [feat_copies[i] for i in used]
    allrec = existing + added
    order = sorted(range(len(allrec)), key=lambda k: allrec[k].FeatureTag)
    remap = {old: new for new, old in enumerate(order)}
    fl.FeatureRecord = [allrec[k] for k in order]
    fl.FeatureCount = len(fl.FeatureRecord)
    for sr in dst.ScriptList.ScriptRecord:
        for ls in ([sr.Script.DefaultLangSys] if sr.Script.DefaultLangSys else []) + [l.LangSys for l in sr.Script.LangSysRecord]:
            ls.FeatureIndex = sorted(remap[k] for k in ls.FeatureIndex)
            ls.FeatureCount = len(ls.FeatureIndex)
            if ls.ReqFeatureIndex != 0xFFFF:
                ls.ReqFeatureIndex = remap[ls.ReqFeatureIndex]
    src_to_dst = {i: remap[len(existing) + n] for n, i in enumerate(used)}

    # Copy the source script records with remapped feature indices
    for sr in src.ScriptList.ScriptRecord:
        if sr.ScriptTag not in script_tags:
            continue
        sr2 = copy.deepcopy(sr)
        for ls in ([sr2.Script.DefaultLangSys] if sr2.Script.DefaultLangSys else []) + [l.LangSys for l in sr2.Script.LangSysRecord]:
            ls.FeatureIndex = sorted(src_to_dst[k] for k in ls.FeatureIndex)
            ls.FeatureCount = len(ls.FeatureIndex)
            if ls.ReqFeatureIndex != 0xFFFF:
                ls.ReqFeatureIndex = src_to_dst[ls.ReqFeatureIndex]
        dst.ScriptList.ScriptRecord.append(sr2)
    dst.ScriptList.ScriptRecord.sort(key=lambda s: s.ScriptTag)
    dst.ScriptList.ScriptCount = len(dst.ScriptList.ScriptRecord)
    return {"lookups": len(new_lookups), "features": len(used)}


def _clean_simple_glyph(gl) -> None:
    """Mask reserved/overlap bits (0xC0), strip bytecode, and drop consecutive duplicate nodes."""
    if hasattr(gl, "program"):
        gl.program.fromBytecode(b"")
    if gl.numberOfContours <= 0 or getattr(gl, "flags", None) is None:
        return
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    import array

    new_coords, new_flags, new_ends = [], [], []
    start = 0
    for end in gl.endPtsOfContours:
        pts = list(gl.coordinates[start:end + 1])
        fls = [f & 0x3F for f in gl.flags[start:end + 1]]
        c_pts, c_fls = [], []
        for pt, fl in zip(pts, fls):
            if c_pts and pt == c_pts[-1]:
                # Keep on-curve flag if either duplicate point is on-curve
                c_fls[-1] |= (fl & 0x01)
                continue
            c_pts.append(pt)
            c_fls.append(fl)
        if len(c_pts) > 1 and c_pts[-1] == c_pts[0]:
            c_fls[0] |= (c_fls[-1] & 0x01)
            c_pts.pop()
            c_fls.pop()
        new_coords.extend(c_pts)
        new_flags.extend(c_fls)
        new_ends.append(len(new_coords) - 1)
        start = end + 1
    gl.coordinates = GlyphCoordinates(new_coords)
    gl.flags = array.array("B", new_flags)
    gl.endPtsOfContours = new_ends


def sort_set_coverages(obj, gid_map: Dict[str, int], seen=None) -> None:
    """Sort pure-set Coverage.glyphs by GlyphID (ChainContext/Context Format 3 & MarkGlyphSetsDef)."""
    if seen is None:
        seen = set()
    if id(obj) in seen:
        return
    seen.add(id(obj))
    if isinstance(obj, (ot.ChainContextSubst, ot.ChainContextPos)) and getattr(obj, "Format", None) == 3:
        for attr in ("BacktrackCoverage", "InputCoverage", "LookAheadCoverage"):
            for cov in getattr(obj, attr, None) or []:
                cov.glyphs.sort(key=gid_map.__getitem__)
        return
    if isinstance(obj, (ot.ContextSubst, ot.ContextPos)) and getattr(obj, "Format", None) == 3:
        for cov in getattr(obj, "Coverage", None) or []:
            cov.glyphs.sort(key=gid_map.__getitem__)
        return
    if isinstance(obj, ot.MarkGlyphSetsDef):
        for cov in getattr(obj, "Coverage", None) or []:
            cov.glyphs.sort(key=gid_map.__getitem__)
        return
    if isinstance(obj, list):
        for v in obj:
            sort_set_coverages(v, gid_map, seen)
    elif hasattr(obj, "__dict__"):
        for v in obj.__dict__.values():
            sort_set_coverages(v, gid_map, seen)


def merge_script(pg_path: Path, noto_path: Path, key: str, out: Path, work: Path) -> Dict[str, int]:
    spec = SCRIPTS[key]
    work.mkdir(parents=True, exist_ok=True)
    sub = work / f"noto_{key}_subset.ttf"
    subset_noto(noto_path, spec["ranges"], spec["tags"], sub)
    pg = TTFont(str(pg_path))

    # Ensure distinct shared shaping glyphs (ZWNJ=uni200C, ZWJ=uni200D, dottedcircle=uni25CC)
    pg_cmap = pg.getBestCmap()
    pg_order_set = set(pg.getGlyphOrder())
    shared_targets = {0x200C: "uni200C", 0x200D: "uni200D", 0x25CC: pg_cmap.get(0x25CC, "uni25CC")}
    from fontTools.ttLib.tables._g_l_y_f import Glyph
    for cp, target_name in ((0x200C, "uni200C"), (0x200D, "uni200D")):
        if pg_cmap.get(cp) != target_name:
            if target_name not in pg_order_set:
                pg.setGlyphOrder(pg.getGlyphOrder() + [target_name])
                pg_order_set.add(target_name)
                pg["glyf"][target_name] = Glyph()
                pg["hmtx"][target_name] = (0, 0)
            for st in pg["cmap"].tables:
                if st.isUnicode():
                    st.cmap[cp] = target_name
            pg_cmap[cp] = target_name

    # Alias Noto's ZWNJ/ZWJ/dottedcircle to PocketGull's shared glyph names so GSUB/GPOS rules match
    raw_ncmap = TTFont(str(sub)).getBestCmap()
    shared_alias = {}
    for cp in SHARED:
        if cp in raw_ncmap and cp in shared_targets:
            shared_alias[raw_ncmap[cp]] = shared_targets[cp]
    noto = load_renamed(sub, spec["prefix"], shared_alias)

    # Glyphs (skip .notdef and any shared glyphs already present in PocketGull)
    pg_order_set = set(pg.getGlyphOrder())
    new_glyphs = [g for g in noto.getGlyphOrder() if g != ".notdef" and g not in pg_order_set]
    pg.setGlyphOrder(pg.getGlyphOrder() + new_glyphs)
    for g in new_glyphs:
        gl = noto["glyf"][g]
        _clean_simple_glyph(gl)
        pg["glyf"][g] = gl
        pg["hmtx"][g] = noto["hmtx"][g]
    # Composite references are already prefixed (renamed at load)

    # cmap: the script's codepoints now point at the Noto glyphs (shared shaping chars stay PocketGull's)
    ncmap = noto.getBestCmap()
    remapped_cps = set()
    for st in pg["cmap"].tables:
        if not st.isUnicode():
            continue
        for a, b in spec["ranges"]:
            for cp in range(a, b + 1):
                if cp > 0xFFFF and st.format == 4:
                    continue
                if cp in ncmap:
                    st.cmap[cp] = ncmap[cp]
                    remapped_cps.add(cp)
    remapped = len(remapped_cps)
    # Shared chars missing from PocketGull entirely
    for cp in SHARED:
        if cp in ncmap and cp not in pg.getBestCmap():
            for st in pg["cmap"].tables:
                if st.isUnicode():
                    st.cmap[cp] = ncmap[cp]

    # GDEF: glyph classes + mark filtering sets
    pgd, nd = pg["GDEF"].table, noto["GDEF"].table
    if nd.GlyphClassDef:
        pgd.GlyphClassDef.classDefs.update(nd.GlyphClassDef.classDefs)
    mfs_offset = 0
    if getattr(nd, "MarkGlyphSetsDef", None):
        if not getattr(pgd, "MarkGlyphSetsDef", None):
            m = ot.MarkGlyphSetsDef()
            m.MarkSetTableFormat = 1
            m.Coverage = []
            m.MarkSetCount = 0
            pgd.MarkGlyphSetsDef = m
            pgd.Version = 0x00010002
        mfs_offset = len(pgd.MarkGlyphSetsDef.Coverage)
        pgd.MarkGlyphSetsDef.Coverage += copy.deepcopy(nd.MarkGlyphSetsDef.Coverage)
        pgd.MarkGlyphSetsDef.MarkSetCount = len(pgd.MarkGlyphSetsDef.Coverage)
    mac_offset = 0
    if getattr(nd, "MarkAttachClassDef", None) and nd.MarkAttachClassDef.classDefs:
        if not getattr(pgd, "MarkAttachClassDef", None):
            mc = ot.MarkAttachClassDef()
            mc.classDefs = {}
            pgd.MarkAttachClassDef = mc
        mac_offset = max(pgd.MarkAttachClassDef.classDefs.values(), default=0)
        for gname, cls in nd.MarkAttachClassDef.classDefs.items():
            if cls + mac_offset > 255:
                raise RuntimeError(f"MarkAttachClass overflow: {cls + mac_offset}")
            pgd.MarkAttachClassDef.classDefs[gname] = cls + mac_offset

    r_gsub = import_layout(pg, noto, "GSUB", spec["tags"], mfs_offset, mac_offset)
    r_gpos = import_layout(pg, noto, "GPOS", spec["tags"], mfs_offset, mac_offset)

    gid_map = {g: i for i, g in enumerate(pg.getGlyphOrder())}
    for tag in ("GDEF", "GSUB", "GPOS"):
        if tag in pg:
            sort_set_coverages(pg[tag].table, gid_map)

    pg["glyf"].padding = 2
    out.parent.mkdir(parents=True, exist_ok=True)
    pg.save(str(out))
    return {"glyphs": len(new_glyphs), "cmap": remapped, "gsub_lookups": r_gsub["lookups"], "gpos_lookups": r_gpos["lookups"]}


def main() -> None:
    ap = argparse.ArgumentParser(description="Import a complete script (glyphs + shaping) from a Noto font")
    ap.add_argument("pocketgull", type=Path)
    ap.add_argument("noto", type=Path, help="Static Noto TTF (instance a variable Noto first)")
    ap.add_argument("--script", default="deva", choices=sorted(SCRIPTS))
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    r = merge_script(args.pocketgull, args.noto, args.script, args.out, args.out.parent / "_work")
    print(f"  ✓ {args.pocketgull.name}: +{r['glyphs']} Noto glyphs, {r['cmap']} codepoints remapped, "
          f"{r['gsub_lookups']} GSUB + {r['gpos_lookups']} GPOS lookups imported -> {args.out}")


if __name__ == "__main__":
    main()
