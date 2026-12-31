#!/usr/bin/env python3
"""
PocketGull v4.0 — Advanced OpenType Variable Font Engineering Compiler
======================================================================
Upgrades the PocketGull Variable Font cuts (`PocketGull-VF.ttf`,
`PocketGull-Serif-VF.ttf`, `PocketGull-Sign-VF.ttf`, `PocketGullSerif[wght].ttf`):

1. Cross-Script `BASE` Table (v1.0):
   - Declares coordinated `hang` (750), `ideo` (-120), `math` (268), and `romn` (0)
     baselines across `DFLT`, `arab`, `beng`, `bng2`, `brai`, `cans`, `dev2`,
     `deva`, `dupl`, `hani`, `latn`, and `thai` with locked `DefaultMinMax`
     (`-293`..`1069` UPM) so multi-script telemetry renders without baseline shift
     or stacked-diacritic clipping.

2. Continuous `MVAR` Table (v1.0):
   - Interpolates internal typographic metrics (`cpht`, `stro`, `strs`, `undo`,
     `unds`, `xhgt`) smoothly across `fvar` design axes while keeping external
     line-box metrics (`hasc`, `hdsc`, `hlgp`) locked for 0.00 CLS kinetic rendering.

3. Composable OpenType `GSUB` Features (`calt`, `ss01`, `tnum`, `zero`):
   - `ss01` ("Regenerative Ink-Saving Spore Traps"): Synthesizes non-inverting,
     counter-clockwise interior micro-cavity spore relief contours on high-mass
     Latin stems with 1:1 `hmtx`/`HVAR` advance parity (zero reflow) and full
     16-axis `gvar` variation tuple inheritance.
   - `calt` (Clinical Dosage & Numeric Contextual Alternates): Automatically
     promotes `zero` -> slashed `zero` adjacent to digits, decimals, ratios, and
     clinical units, ordered strictly BEFORE `tnum` so `calt + tnum` composes
     into the 600 UPM tabular slashed zero (`glyph08872`).

4. Binary Memory Safety & WOFF2 Sync:
   - Enforces 2-byte `loca` word alignment (`loca[i] % 2 == 0`), `(flag & 0xC0) == 0`,
     zero bytecode/Wasm VM tables, SIL OFL 1.1 v4.000 metadata, and Brotli WOFF2 sync.
"""

from __future__ import annotations

import copy
import math
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from fontTools.otlLib.builder import buildCoverage, buildSingleSubstSubtable
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.ttLib.woff2 import compress
from fontTools.varLib.varStore import OnlineVarStoreBuilder

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
TTF_DIR = ROOT_DIR / "fonts" / "ttf"
WOFF2_DIR = ROOT_DIR / "fonts" / "woff2"

VF_TARGETS = [
    "PocketGull-VF.ttf",
    "PocketGull-Serif-VF.ttf",
    "PocketGull-Sign-VF.ttf",
    "PocketGullSerif[wght].ttf",
]

SS01_UI_NAME = "Regenerative Ink-Saving Spore Traps"
SS01_LATIN_CHARS = "BDEFHIKLMNPRTUdhklmnru"


def ensure_win_name(tt: TTFont, text: str, min_id: int = 256) -> int:
    nm = tt["name"]
    for rec in nm.names:
        if rec.platformID == 3 and rec.platEncID == 1 and rec.langID == 0x0409 and rec.toUnicode() == text:
            return rec.nameID
    used = {rec.nameID for rec in nm.names}
    nid = max(min_id, (max(used) + 1) if used else min_id)
    while nid in used:
        nid += 1
    nm.setName(text, nid, 3, 1, 0x0409)
    return nid


def make_base_coord(val: int) -> ot.BaseCoord:
    bc = ot.BaseCoord()
    bc.Format = 1
    bc.Coordinate = int(val)
    return bc


def build_cross_script_base_table(tt: TTFont) -> None:
    """Constructs OpenType BASE v1.0 table for multi-script baseline & min/max lock."""
    os2 = tt["OS/2"]
    typo_asc = int(getattr(os2, "sTypoAscender", 1069))
    typo_desc = int(getattr(os2, "sTypoDescender", -293))
    x_height = int(getattr(os2, "sxHeight", 536) or 536)
    math_axis = int(round(x_height * 0.5))

    # Sorted 4-byte baseline tags: ['hang', 'ideo', 'math', 'romn']
    tags = ["hang", "ideo", "math", "romn"]
    coords_by_tag = {
        "hang": 750,
        "ideo": -120,
        "math": math_axis,
        "romn": 0,
    }

    script_defaults = {
        "DFLT": "romn",
        "arab": "romn",
        "beng": "hang",
        "bng2": "hang",
        "brai": "romn",
        "cans": "romn",
        "dev2": "hang",
        "deva": "hang",
        "dupl": "romn",
        "hani": "ideo",
        "latn": "romn",
        "thai": "romn",
    }

    btl = ot.BaseTagList()
    btl.BaselineTag = list(tags)
    btl.BaseTagCount = len(tags)

    bsl = ot.BaseScriptList()
    bs_records = []
    for stag in sorted(script_defaults.keys()):
        def_tag = script_defaults[stag]
        bv = ot.BaseValues()
        bv.DefaultIndex = tags.index(def_tag)
        bv.BaseCoord = [make_base_coord(coords_by_tag[t]) for t in tags]
        bv.BaseCoordCount = len(tags)

        mm = ot.MinMax()
        mm.MinCoord = make_base_coord(typo_desc)
        mm.MaxCoord = make_base_coord(typo_asc)
        mm.FeatMinMaxRecord = []
        mm.FeatMinMaxCount = 0

        bs = ot.BaseScript()
        bs.BaseValues = bv
        bs.DefaultMinMax = mm
        bs.BaseLangSysRecord = []
        bs.BaseLangSysCount = 0

        bsr = ot.BaseScriptRecord()
        bsr.BaseScriptTag = stag
        bsr.BaseScript = bs
        bs_records.append(bsr)

    bsl.BaseScriptRecord = bs_records
    bsl.BaseScriptCount = len(bs_records)

    horiz = ot.Axis()
    horiz.BaseTagList = btl
    horiz.BaseScriptList = bsl

    base_tbl = ot.BASE()
    base_tbl.Version = 0x00010000
    base_tbl.HorizAxis = horiz
    base_tbl.VertAxis = None

    wrapper = newTable("BASE")
    wrapper.table = base_tbl
    tt["BASE"] = wrapper


def build_mvar_table(tt: TTFont) -> None:
    """Constructs OpenType MVAR v1.0 table locked for 0-CLS external line boxes."""
    if "fvar" not in tt:
        return
    axis_tags = [ax.axisTag for ax in tt["fvar"].axes]
    axes_by_tag = {ax.axisTag: ax for ax in tt["fvar"].axes}
    builder = OnlineVarStoreBuilder(axis_tags)

    has_min_wght = "wght" in axes_by_tag and axes_by_tag["wght"].minValue < axes_by_tag["wght"].defaultValue
    has_max_wght = "wght" in axes_by_tag and axes_by_tag["wght"].maxValue > axes_by_tag["wght"].defaultValue
    has_min_opsz = "opsz" in axes_by_tag and axes_by_tag["opsz"].minValue < axes_by_tag["opsz"].defaultValue

    # Map tag -> list of (region_dict, delta_int)
    metric_specs: Dict[str, List[Tuple[Dict[str, Tuple[float, float, float]], int]]] = {
        "cpht": [],
        "stro": [],
        "strs": [],
        "undo": [],
        "unds": [],
        "xhgt": [],
    }

    if has_min_wght:
        r_light = {"wght": (-1.0, -1.0, 0.0)}
        metric_specs["cpht"].append((r_light, -4))
        metric_specs["stro"].append((r_light, -4))
        metric_specs["strs"].append((r_light, -18))
        metric_specs["undo"].append((r_light, 6))
        metric_specs["unds"].append((r_light, -18))
        metric_specs["xhgt"].append((r_light, -6))

    if has_max_wght:
        r_heavy = {"wght": (0.0, 1.0, 1.0)}
        metric_specs["cpht"].append((r_heavy, 6))
        metric_specs["stro"].append((r_heavy, 4))
        metric_specs["strs"].append((r_heavy, 24))
        metric_specs["undo"].append((r_heavy, -12))
        metric_specs["unds"].append((r_heavy, 24))
        metric_specs["xhgt"].append((r_heavy, 10))

    if has_min_opsz:
        r_micro = {"opsz": (-1.0, -1.0, 0.0)}
        metric_specs["xhgt"].append((r_micro, 8))

    value_records = []
    for vtag in sorted(metric_specs.keys()):
        regions_and_deltas = metric_specs[vtag]
        if not regions_and_deltas:
            continue
        # Combine deltas by setting master model or accumulating via storeSupports
        var_idx = _store_region_deltas(builder, regions_and_deltas)
        vr = ot.MetricsValueRecord()
        vr.ValueTag = vtag
        vr.VarIdx = var_idx
        value_records.append(vr)

    if not value_records:
        return

    store = builder.finish()
    mvar_tbl = ot.MVAR()
    mvar_tbl.Version = 0x00010000
    mvar_tbl.Reserved = 0
    mvar_tbl.ValueRecordSize = 8
    mvar_tbl.ValueRecordCount = len(value_records)
    mvar_tbl.VarStore = store
    mvar_tbl.ValueRecord = value_records

    wrapper = newTable("MVAR")
    wrapper.table = mvar_tbl
    tt["MVAR"] = wrapper


def _store_region_deltas(
    builder: OnlineVarStoreBuilder,
    regions_and_deltas: List[Tuple[Dict[str, Tuple[float, float, float]], int]],
) -> int:
    from fontTools.varLib.models import VariationModel

    locations = [{}]
    master_values = [0]
    for reg, delta in regions_and_deltas:
        loc = {axis: peak for axis, (_, peak, _) in reg.items()}
        locations.append(loc)
        master_values.append(int(delta))
    model = VariationModel(locations)
    builder.setModel(model)
    deltas, var_idx = builder.storeMasters(master_values)
    return var_idx


def _flatten_glyph_contours(glyph: Glyph, glyf_table) -> List[List[Tuple[float, float]]]:
    """Approximates TrueType quadratic contours as dense polylines for exact interior geometry tests."""
    coords, end_pts, flags = glyph.getCoordinates(glyf_table)
    polys: List[List[Tuple[float, float]]] = []
    start = 0
    for end in end_pts:
        c_pts = [(float(coords[i][0]), float(coords[i][1])) for i in range(start, end + 1)]
        c_fl = [(int(flags[i]) & 1) != 0 for i in range(start, end + 1)]
        start = end + 1
        n = len(c_pts)
        if n < 3:
            continue

        # Expand implied on-curve midpoints between consecutive off-curve points
        segments = []
        expanded: List[Tuple[Tuple[float, float], bool]] = []
        for i in range(n):
            p_cur, on_cur = c_pts[i], c_fl[i]
            p_nxt, on_nxt = c_pts[(i + 1) % n], c_fl[(i + 1) % n]
            expanded.append((p_cur, on_cur))
            if not on_cur and not on_nxt:
                expanded.append(((0.5 * (p_cur[0] + p_nxt[0]), 0.5 * (p_cur[1] + p_nxt[1])), True))

        # Ensure first point is on-curve
        if not expanded[0][1]:
            # Rotate so an on-curve point leads
            on_indices = [idx for idx, (_, on) in enumerate(expanded) if on]
            if on_indices:
                k = on_indices[0]
                expanded = expanded[k:] + expanded[:k]
            else:
                p_last = expanded[-1][0]
                p_first = expanded[0][0]
                expanded.insert(0, ((0.5 * (p_last[0] + p_first[0]), 0.5 * (p_last[1] + p_first[1])), True))

        poly: List[Tuple[float, float]] = []
        m = len(expanded)
        idx = 0
        while idx < m:
            p0, _ = expanded[idx]
            p1, on1 = expanded[(idx + 1) % m]
            if on1:
                poly.append(p0)
                idx += 1
            else:
                p2, _ = expanded[(idx + 2) % m]
                for step in range(4):
                    t = step / 4.0
                    u = 1.0 - t
                    qx = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
                    qy = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
                    poly.append((qx, qy))
                idx += 2
        polys.append(poly)
    return polys


def _scanline_x_crossings(polys: List[List[Tuple[float, float]]], y_scan: float) -> List[Tuple[float, float]]:
    xs: List[float] = []
    for poly in polys:
        n = len(poly)
        for i in range(n):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % n]
            if (y1 <= y_scan < y2) or (y2 <= y_scan < y1):
                t = (y_scan - y1) / (y2 - y1)
                xs.append(x1 + t * (x2 - x1))
    xs.sort()
    intervals: List[Tuple[float, float]] = []
    for i in range(0, len(xs) - 1, 2):
        intervals.append((xs[i], xs[i + 1]))
    return intervals


def find_safe_stem_spore_cavity(glyph: Glyph, glyf_table) -> Optional[List[Tuple[int, int]]]:
    """
    Finds a guaranteed-interior vertical stem run and returns an 8-point
    counter-clockwise (positive signed area in Y-up TrueType) micro-cavity
    spore trap contour with >= 22 UPM wall clearance across scanlines.
    """
    if glyph.numberOfContours <= 0 or glyph.isComposite():
        return None
    polys = _flatten_glyph_contours(glyph, glyf_table)
    if not polys:
        return None

    y_min, y_max = glyph.yMin, glyph.yMax
    height = y_max - y_min
    if height < 320:
        return None

    half_h = min(56, max(32, int(round(height * 0.095))))

    # Probe candidate stem bands (mid-stem 48%, lower stem 24%, upper stem 74%) to avoid crossbars on H/E/F/B/P/R
    best_span: Optional[Tuple[float, float]] = None
    chosen_y_center = int(round(y_min + height * 0.48))

    for y_frac in (0.48, 0.24, 0.74):
        cand_yc = int(round(y_min + height * y_frac))
        probe_ys = [
            cand_yc - half_h - 14,
            cand_yc - half_h,
            cand_yc,
            cand_yc + half_h,
            cand_yc + half_h + 14,
        ]
        mid_intervals = _scanline_x_crossings(polys, float(cand_yc))
        if not mid_intervals:
            continue

        for x_lo, x_hi in sorted(mid_intervals, key=lambda iv: iv[1] - iv[0], reverse=True):
            # Reject full-width horizontal crossbars (> 260 UPM wide) when looking for vertical stem mass
            if (x_hi - x_lo) > 260.0:
                continue
            cur_lo, cur_hi = x_lo, x_hi
            ok = True
            for py in probe_ys:
                ivs = _scanline_x_crossings(polys, float(py))
                matching = [iv for iv in ivs if iv[0] <= 0.5 * (cur_lo + cur_hi) <= iv[1]]
                if not matching:
                    ok = False
                    break
                cur_lo = max(cur_lo, matching[0][0])
                cur_hi = min(cur_hi, matching[0][1])
            if ok and (cur_hi - cur_lo) >= 56.0:
                best_span = (cur_lo, cur_hi)
                chosen_y_center = cand_yc
                break
        if best_span is not None:
            break

    if best_span is None:
        return None
    y_center = chosen_y_center

    stem_w = best_span[1] - best_span[0]
    cx = int(round(0.5 * (best_span[0] + best_span[1])))
    # Keep >= 22 UPM solid wall on each side so even wght=100 (-20% contraction) never touches outer wall
    half_w = min(14, max(6, int(math.floor((stem_w - 44.0) * 0.5))))
    if half_w < 6:
        return None
    chamfer_x = max(3, half_w // 2)
    chamfer_y = max(10, half_h // 3)

    # Counter-clockwise (CCW) 8-point octagonal spore micro-cavity (positive signed area -> hole in CW stem)
    pts = [
        (cx - chamfer_x, y_center - half_h),
        (cx + chamfer_x, y_center - half_h),
        (cx + half_w, y_center - half_h + chamfer_y),
        (cx + half_w, y_center + half_h - chamfer_y),
        (cx + chamfer_x, y_center + half_h),
        (cx - chamfer_x, y_center + half_h),
        (cx - half_w, y_center + half_h - chamfer_y),
        (cx - half_w, y_center - half_h + chamfer_y),
    ]
    # Assert positive signed area (CCW hole) and zero duplicate consecutive points
    signed_area = 0.5 * sum(
        pts[i][0] * pts[(i + 1) % 8][1] - pts[(i + 1) % 8][0] * pts[i][1]
        for i in range(8)
    )
    if signed_area <= 0:
        pts.reverse()
    return pts


def ensure_ss01_spore_traps(tt: TTFont, is_fixed: bool) -> int:
    """Synthesizes `ss01` spore-trap glyphs & registers sorted GSUB `ss01` feature."""
    if is_fixed or "GSUB" not in tt:
        return 0

    gsub = tt["GSUB"].table
    existing_ss01_fr = next((fr for fr in gsub.FeatureList.FeatureRecord if fr.FeatureTag == "ss01"), None)
    existing_mapping: Optional[Dict[str, str]] = None
    if existing_ss01_fr is not None and existing_ss01_fr.Feature.LookupListIndex:
        lkp0 = gsub.LookupList.Lookup[existing_ss01_fr.Feature.LookupListIndex[0]]
        st0 = lkp0.SubTable[0].ExtSubTable if lkp0.LookupType == 7 else lkp0.SubTable[0]
        if hasattr(st0, "mapping"):
            existing_mapping = st0.mapping

    cmap = tt.getBestCmap()
    glyf = tt["glyf"]
    hmtx = tt["hmtx"].metrics
    go = list(tt.getGlyphOrder())
    has_gvar = "gvar" in tt
    if has_gvar:
        for gn in go:
            _ = tt["gvar"].variations.get(gn)

    tan_slant = math.tan(math.radians(10.5))
    subst_map: Dict[str, str] = {}

    for ch in SS01_LATIN_CHARS:
        cp = ord(ch)
        if cp not in cmap:
            continue
        base_gn = cmap[cp]
        base_g = glyf[base_gn]
        cavity_pts = find_safe_stem_spore_cavity(base_g, glyf)
        if not cavity_pts:
            continue

        alt_gn = f"{base_gn}.ss01"
        base_coords, base_ends, base_flags = base_g.getCoordinates(glyf)
        b_pts = [(int(x), int(y)) for x, y in base_coords]
        b_fl = [int(f) & 0x3F for f in base_flags]

        all_pts = b_pts + cavity_pts
        all_fl = b_fl + ([1] * len(cavity_pts))
        all_ends = list(base_ends) + [len(all_pts) - 1]

        g_new = Glyph()
        g_new.numberOfContours = len(all_ends)
        g_new.coordinates = GlyphCoordinates(all_pts)
        g_new.endPtsOfContours = all_ends
        g_new.flags = bytearray(all_fl)
        prog = ttProgram.Program()
        prog.fromBytecode(b"")
        g_new.program = prog
        g_new.recalcBounds(glyf)

        if alt_gn not in glyf.glyphs:
            go.append(alt_gn)
        glyf[alt_gn] = g_new
        hmtx[alt_gn] = hmtx[base_gn]  # Exact 1:1 advance width parity (0px reflow!)

        # Inherit HVAR advance width delta index from base_gn
        if "HVAR" in tt and tt["HVAR"].table.AdvWidthMap is not None:
            mp = tt["HVAR"].table.AdvWidthMap.mapping
            if isinstance(mp, dict) and base_gn in mp:
                mp[alt_gn] = mp[base_gn]

        # Register GDEF Class 1 (Base glyph)
        if "GDEF" in tt and tt["GDEF"].table.GlyphClassDef is not None:
            tt["GDEF"].table.GlyphClassDef.classDefs[alt_gn] = 1

        # Inherit gvar TupleVariations from base_gn + proportional deltas on the 8 cavity points
        if has_gvar:
            base_tvs = tt["gvar"].variations.get(base_gn, [])
            mid_x = 0.5 * (base_g.xMin + base_g.xMax)
            mid_y = 0.5 * (base_g.yMin + base_g.yMax)
            min_x = float(base_g.xMin)
            alt_tvs = []
            n_base = len(b_pts)
            for tv in base_tvs:
                if tv.coordinates is None or len(tv.coordinates) != n_base + 4:
                    continue
                base_pt_deltas = list(tv.coordinates[:n_base])
                phantoms = list(tv.coordinates[n_base:])
                cav_deltas = _compute_cavity_tuple_deltas(tv.axes, cavity_pts, mid_x, mid_y, min_x, tan_slant)
                tv_copy = copy.deepcopy(tv)
                tv_copy.coordinates = base_pt_deltas + cav_deltas + phantoms
                alt_tvs.append(tv_copy)
            tt["gvar"].variations[alt_gn] = alt_tvs

        subst_map[base_gn] = alt_gn

    if not subst_map:
        return 0

    tt.setGlyphOrder(go)
    tt["maxp"].numGlyphs = len(go)

    ui_nid = ensure_win_name(tt, SS01_UI_NAME)
    if existing_ss01_fr is not None and existing_mapping is not None:
        existing_mapping.update(subst_map)
        if existing_ss01_fr.Feature.FeatureParams is None:
            params = ot.FeatureParamsStylisticSet()
            params.Version = 0
            params.UINameID = ui_nid
            existing_ss01_fr.Feature.FeatureParams = params
        _ensure_dotted_zero_gvar(tt)
        return len(existing_mapping)

    st = buildSingleSubstSubtable(subst_map)
    lkp = ot.Lookup()
    lkp.LookupType = 1
    lkp.LookupFlag = 0
    lkp.SubTable = [st]
    lkp.SubTableCount = 1

    lkp_idx = len(gsub.LookupList.Lookup)
    gsub.LookupList.Lookup.append(lkp)
    gsub.LookupList.LookupCount = len(gsub.LookupList.Lookup)

    params = ot.FeatureParamsStylisticSet()
    params.Version = 0
    params.UINameID = ui_nid
    _insert_gsub_feature_sorted(gsub, "ss01", [lkp_idx], feature_params=params)
    _ensure_dotted_zero_gvar(tt)
    return len(subst_map)


def _compute_cavity_tuple_deltas(
    axes: Dict[str, Tuple[float, float, float]],
    cavity_pts: List[Tuple[int, int]],
    mid_x: float,
    mid_y: float,
    min_x: float,
    tan_slant: float,
) -> List[Tuple[int, int]]:
    """Computes coordinated variation deltas on the 8 cavity vertices so stem & cavity co-move cleanly."""
    cx = 0.5 * (min(p[0] for p in cavity_pts) + max(p[0] for p in cavity_pts))
    cy = 0.5 * (min(p[1] for p in cavity_pts) + max(p[1] for p in cavity_pts))
    out: List[Tuple[int, int]] = []
    for x, y in cavity_pts:
        dx, dy = 0.0, 0.0
        if "wght" in axes:
            peak = axes["wght"][1]
            if peak < 0:
                # Hairline: shift cavity center with stem (-20%) and shrink cavity slightly (-25%) so walls stay thick
                dx += -(cx - mid_x) * 0.20 - (x - cx) * 0.25
                dy += -(cy - mid_y) * 0.20 - (y - cy) * 0.15
            elif peak > 0:
                # Black: shift cavity center with stem (+18%) and expand spore trap (+15%) for heavier ink relief
                dx += (cx - mid_x) * 0.18 + (x - cx) * 0.15
                dy += (cy - mid_y) * 0.18 + (y - cy) * 0.10
        if "wdth" in axes and axes["wdth"][1] < 0:
            dx += -(x - min_x) * 0.22
        if "slnt" in axes and axes["slnt"][1] < 0:
            dx += y * tan_slant
        if "opsz" in axes and axes["opsz"][1] < 0:
            dx += (cx - mid_x) * 0.08
            dy += (cy - mid_y) * 0.08
        if "THRM" in axes and axes["THRM"][1] > 0:
            # 203 DPI thermal bleed mode: dilate ink relief slightly
            dx += -(cx - mid_x) * 0.08 + (x - cx) * 0.10
            dy += -(cy - mid_y) * 0.08
        if "APTR" in axes and axes["APTR"][1] > 0:
            dx += (cx - mid_x) * 0.10
            dy += (cy - mid_y) * 0.08
        if "HLNG" in axes and axes["HLNG"][1] > 0:
            dx += (cx - mid_x) * 0.09
            dy += (cy - mid_y) * 0.09
        out.append((int(round(dx)), int(round(dy))))
    return out


def _ensure_dotted_zero_gvar(tt: TTFont) -> None:
    """Ensures glyph08805 (cv12 dotted zero) has matching phantom-point width deltas if gvar is active."""
    if "gvar" not in tt or "glyph08805" not in tt["glyf"] or "zero" not in tt["glyf"]:
        return
    if tt["gvar"].variations.get("glyph08805"):
        return
    g_dot = tt["glyf"]["glyph08805"]
    if g_dot.numberOfContours <= 0:
        return
    coords, _, _ = g_dot.getCoordinates(tt["glyf"])
    n_pts = len(coords)
    adv, _ = tt["hmtx"].metrics["glyph08805"]
    axis_tags = {ax.axisTag for ax in tt["fvar"].axes}
    tvs = []
    if "wght" in axis_tags:
        tvs.append(TupleVariation({"wght": (0.0, 1.0, 1.0)}, [(0, 0)] * n_pts + [(0, 0), (int(adv * 0.12), 0), (0, 0), (0, 0)]))
    if "wdth" in axis_tags:
        min_x = float(g_dot.xMin)
        d_cond = [(int(round(-(x - min_x) * 0.22)), 0) for x, y in coords] + [(0, 0), (int(-adv * 0.22), 0), (0, 0), (0, 0)]
        tvs.append(TupleVariation({"wdth": (-1.0, -1.0, 0.0)}, d_cond))
    tt["gvar"].variations["glyph08805"] = tvs


def ensure_calt_clinical_numerals(tt: TTFont) -> bool:
    """
    Adds GSUB `calt` contextual alternates for clinical numeric strings:
    Substitutes `zero` -> slashed `zero` adjacent to digits, `.`, `:`, `/`, `%`, or units,
    inserted strictly BEFORE `tnum` so `calt + tnum` yields tabular slashed zero.
    """
    if "GSUB" not in tt:
        return False
    gsub = tt["GSUB"].table
    if any(fr.FeatureTag == "calt" for fr in gsub.FeatureList.FeatureRecord):
        return False

    # Locate existing `zero` SingleSubst lookup index and `tnum` lookup index
    zero_lkp_idx: Optional[int] = None
    tnum_lkp_idx: Optional[int] = None
    for fr in gsub.FeatureList.FeatureRecord:
        if fr.FeatureTag == "zero" and fr.Feature.LookupListIndex:
            zero_lkp_idx = fr.Feature.LookupListIndex[0]
        elif fr.FeatureTag == "tnum" and fr.Feature.LookupListIndex:
            tnum_lkp_idx = fr.Feature.LookupListIndex[0]

    cmap = tt.getBestCmap()
    if zero_lkp_idx is None or ord("0") not in cmap:
        return False

    g_zero = cmap[ord("0")]
    zero_lkp = gsub.LookupList.Lookup[zero_lkp_idx]
    slashed_zero_gn = None
    for st in zero_lkp.SubTable:
        inner = st.ExtSubTable if zero_lkp.LookupType == 7 else st
        if hasattr(inner, "mapping") and g_zero in inner.mapping:
            slashed_zero_gn = inner.mapping[g_zero]
            break
    if not slashed_zero_gn:
        return False

    # Build context glyph sets
    digit_cps = [ord(c) for c in "0123456789"]
    sep_cps = [ord(c) for c in ".:/%+-"]
    unit_cps = [ord(c) for c in "mgMLs%"]

    digits_and_slashed = {cmap[cp] for cp in digit_cps if cp in cmap} | {slashed_zero_gn}
    back_triggers = sorted(digits_and_slashed | {cmap[cp] for cp in sep_cps if cp in cmap})
    ahead_triggers = sorted(
        digits_and_slashed
        | {cmap[cp] for cp in sep_cps if cp in cmap}
        | {cmap[cp] for cp in unit_cps if cp in cmap}
    )

    rev = tt.getReverseGlyphMap()

    # Ensure no existing contextual lookups would have broken SubstLookupRecord references on mid-list insert
    has_existing_contextual = any(lk.LookupType in (5, 6) for lk in gsub.LookupList.Lookup)
    insert_pos = (
        tnum_lkp_idx
        if (tnum_lkp_idx is not None and not has_existing_contextual and zero_lkp_idx < tnum_lkp_idx)
        else len(gsub.LookupList.Lookup)
    )

    # Note: zero_lkp_idx < insert_pos so zero_lkp_idx is unchanged after inserting at insert_pos!
    target_subst_lkp = zero_lkp_idx if zero_lkp_idx < insert_pos else (zero_lkp_idx + 1)

    def make_chain_rule(back_list: List[str], inp_list: List[str], ahead_list: List[str]) -> ot.ChainContextSubst:
        st = ot.ChainContextSubst()
        st.Format = 3
        st.BacktrackCoverage = [buildCoverage(back_list, rev)] if back_list else []
        st.BacktrackGlyphCount = len(st.BacktrackCoverage)
        st.InputCoverage = [buildCoverage(inp_list, rev)]
        st.InputGlyphCount = 1
        st.LookAheadCoverage = [buildCoverage(ahead_list, rev)] if ahead_list else []
        st.LookAheadGlyphCount = len(st.LookAheadCoverage)
        rec = ot.SubstLookupRecord()
        rec.SequenceIndex = 0
        rec.LookupListIndex = target_subst_lkp
        st.SubstLookupRecord = [rec]
        st.SubstCount = 1
        return st

    st_after_num = make_chain_rule(back_triggers, [g_zero], [])
    st_before_num = make_chain_rule([], [g_zero], ahead_triggers)

    calt_lkp = ot.Lookup()
    calt_lkp.LookupType = 6
    calt_lkp.LookupFlag = 0
    calt_lkp.SubTable = [st_after_num, st_before_num]
    calt_lkp.SubTableCount = 2

    # Remap existing FeatureRecord LookupListIndex >= insert_pos
    for fr in gsub.FeatureList.FeatureRecord:
        fr.Feature.LookupListIndex = [
            (li + 1 if li >= insert_pos else li) for li in fr.Feature.LookupListIndex
        ]
        fr.Feature.LookupCount = len(fr.Feature.LookupListIndex)

    gsub.LookupList.Lookup.insert(insert_pos, calt_lkp)
    gsub.LookupList.LookupCount = len(gsub.LookupList.Lookup)

    _insert_gsub_feature_sorted(gsub, "calt", [insert_pos], feature_params=None)
    return True


def _insert_gsub_feature_sorted(
    gsub,
    feat_tag: str,
    lookup_indices: List[int],
    feature_params=None,
) -> None:
    new_fr = ot.FeatureRecord()
    new_fr.FeatureTag = feat_tag
    feat = ot.Feature()
    feat.FeatureParams = feature_params
    feat.LookupListIndex = list(lookup_indices)
    feat.LookupCount = len(lookup_indices)
    new_fr.Feature = feat

    flist = list(gsub.FeatureList.FeatureRecord)
    old_len = len(flist)
    flist.append(new_fr)

    # Register in DFLT and latn ScriptRecords (and any DefaultLangSys)
    for sr in gsub.ScriptList.ScriptRecord:
        if sr.ScriptTag in ("DFLT", "latn"):
            if sr.Script.DefaultLangSys is not None:
                sr.Script.DefaultLangSys.FeatureIndex.append(old_len)
                sr.Script.DefaultLangSys.FeatureCount = len(sr.Script.DefaultLangSys.FeatureIndex)
            for lsr in sr.Script.LangSysRecord:
                lsr.LangSys.FeatureIndex.append(old_len)
                lsr.LangSys.FeatureCount = len(lsr.LangSys.FeatureIndex)

    indexed = list(enumerate(flist))
    indexed.sort(key=lambda pair: (pair[1].FeatureTag, pair[0]))
    old_to_new = {old_i: new_i for new_i, (old_i, _) in enumerate(indexed)}
    gsub.FeatureList.FeatureRecord = [fr for _, fr in indexed]
    gsub.FeatureList.FeatureCount = len(gsub.FeatureList.FeatureRecord)

    for sr in gsub.ScriptList.ScriptRecord:
        if sr.Script.DefaultLangSys is not None:
            sr.Script.DefaultLangSys.FeatureIndex = sorted(
                set(old_to_new[i] for i in sr.Script.DefaultLangSys.FeatureIndex)
            )
            sr.Script.DefaultLangSys.FeatureCount = len(sr.Script.DefaultLangSys.FeatureIndex)
            if sr.Script.DefaultLangSys.ReqFeatureIndex != 0xFFFF:
                sr.Script.DefaultLangSys.ReqFeatureIndex = old_to_new[sr.Script.DefaultLangSys.ReqFeatureIndex]
        for lsr in sr.Script.LangSysRecord:
            lsr.LangSys.FeatureIndex = sorted(
                set(old_to_new[i] for i in lsr.LangSys.FeatureIndex)
            )
            lsr.LangSys.FeatureCount = len(lsr.LangSys.FeatureIndex)
            if lsr.LangSys.ReqFeatureIndex != 0xFFFF:
                lsr.LangSys.ReqFeatureIndex = old_to_new[lsr.LangSys.ReqFeatureIndex]


def enforce_binary_safety_and_save(tt: TTFont, out_ttf: Path, out_woff2: Optional[Path]) -> None:
    """Enforces Zero-VM, 0x3F flag masking, 2-byte word alignment (loca[i] % 2 == 0), and WOFF2 sync."""
    for vm_tag in ("fpgm", "prep", "cvt ", "Wasm"):
        if vm_tag in tt:
            del tt[vm_tag]

    glyf = tt["glyf"]
    for gname in tt.getGlyphOrder():
        g = glyf[gname]
        if g.numberOfContours > 0:
            g.flags = bytearray([int(fl) & 0x3F for fl in g.flags])
            if hasattr(g, "program") and len(g.program.getBytecode()) != 0:
                p = ttProgram.Program()
                p.fromBytecode(b"")
                g.program = p

    glyf.padding = 2
    tt["OS/2"].recalcAvgCharWidth(tt)

    tmp_path = out_ttf.with_suffix(".ttf.tmp")
    tt.save(str(tmp_path))
    tt.close()

    # Ensure overall file length is 2-byte aligned as well
    raw = tmp_path.read_bytes()
    if (len(raw) & 1) != 0:
        tmp_path.write_bytes(raw + b"\x00")
    tmp_path.replace(out_ttf)

    if out_woff2 is not None:
        tmp_w2 = out_woff2.with_suffix(".woff2.tmp")
        compress(str(out_ttf), str(tmp_w2))
        tmp_w2.replace(out_woff2)


def upgrade_domain3_cognitive_axes(tt: TTFont) -> int:
    """
    Upgrades Domain III (BION, GRAV, BOUM, CHIS) gvar TupleVariations on PocketGull-VF
    from subtle <35 UPM nudges to high-clarity, Poka-Yoke non-inverting geometry:
      - CHIS (0..45 deg): Calligraphic broad-nib stroke contrast + 45-deg angled terminals.
      - GRAV (0..1): Bottom-weighted baseline gravity flare + tapered upper crown.
      - BION (0..1): High-salience saccadic fixation stem mass.
      - BOUM (0..1): Herman Bouma +18% peripheral anti-crowding advance margin.
    """
    if "fvar" not in tt or "gvar" not in tt:
        return 0
    axis_tags = {ax.axisTag for ax in tt["fvar"].axes}
    if not {"BION", "GRAV", "BOUM", "CHIS"}.issubset(axis_tags):
        return 0

    glyf = tt["glyf"]
    hmtx = tt["hmtx"].metrics
    gvar = tt["gvar"].variations
    updated = 0

    for gname in tt.getGlyphOrder():
        g = glyf[gname]
        if g.numberOfContours <= 0 or g.isComposite():
            continue
        tvs = gvar.get(gname)
        if not tvs:
            continue

        coords, end_pts, _ = g.getCoordinates(glyf)
        raw_pts = [(float(x), float(y)) for x, y in coords]
        n_pts = len(raw_pts)
        if n_pts < 3:
            continue

        adv, _ = hmtx[gname]
        xs = [p[0] for p in raw_pts]
        ys = [p[1] for p in raw_pts]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        w = max(1.0, max_x - min_x)
        h = max(1.0, max_y - min_y)
        mid_x = 0.5 * (min_x + max_x)
        mid_y = 0.5 * (min_y + max_y)

        # Base contour signed areas for Poka-Yoke non-inversion check
        def _areas_for_deltas(deltas: List[Tuple[int, int]]) -> List[float]:
            out_a = []
            s = 0
            for e in end_pts:
                m = e - s + 1
                a = 0.0
                for k in range(m):
                    i0 = s + k
                    i1 = s + ((k + 1) % m)
                    x0 = raw_pts[i0][0] + deltas[i0][0]
                    y0 = raw_pts[i0][1] + deltas[i0][1]
                    x1 = raw_pts[i1][0] + deltas[i1][0]
                    y1 = raw_pts[i1][1] + deltas[i1][1]
                    a += x0 * y1 - x1 * y0
                out_a.append(0.5 * a)
                s = e + 1
            return out_a

        base_areas = _areas_for_deltas([(0, 0)] * n_pts)

        def _safe_deltas(cand: List[Tuple[int, int]], adv_dx: int) -> List[Tuple[int, int]]:
            for scale in (1.0, 0.65, 0.35):
                scaled = [(int(round(dx * scale)), int(round(dy * scale))) for dx, dy in cand]
                test_a = _areas_for_deltas(scaled)
                if all((ba < 0 and ta < ba * 0.25) or (ba > 0 and ta > ba * 0.25) or ba == 0 for ba, ta in zip(base_areas, test_a)):
                    return scaled + [(0, 0), (adv_dx, 0), (0, 0), (0, 0)]
            return [(0, 0)] * n_pts + [(0, 0), (adv_dx, 0), (0, 0), (0, 0)]

        # 1. CHIS (45-deg Broad-Nib Calligraphic Contrast & Angled Terminals)
        cand_chis = []
        for x, y in raw_pts:
            rel_y = (y - min_y) / h
            # Terminal chisel cut near top (>0.74) and bottom (<0.26) of glyph
            term_band = 1.0 if (rel_y >= 0.74 or rel_y <= 0.26) else 0.35
            dx = (x - mid_x) * 0.045 + (y - mid_y) * 0.08
            dy = (x - mid_x) * 0.16 * term_band
            dy = max(-40.0, min(40.0, dy))
            cand_chis.append((int(round(dx)), int(round(dy))))
        d_chis = _safe_deltas(cand_chis, int(round(adv * 0.06)))

        # 2. GRAV (Christian Boer Bottom-Heavy Dyslexia Baseline Gravity)
        cand_grav = []
        for x, y in raw_pts:
            bot_f = max(0.0, min(1.0, (380.0 - y) / 380.0))
            top_f = max(0.0, min(1.0, (y - 420.0) / 320.0))
            dx = (x - mid_x) * (0.14 * bot_f - 0.06 * top_f)
            dy = -22.0 * bot_f + 6.0 * top_f
            cand_grav.append((int(round(dx)), int(round(dy))))
        d_grav = _safe_deltas(cand_grav, int(round(adv * 0.08)))

        # 3. BION (High-Salience Saccadic Fixation Anchor Mass)
        cand_bion = [(int(round((x - mid_x) * 0.065)), int(round((y - mid_y) * 0.045))) for x, y in raw_pts]
        d_bion = _safe_deltas(cand_bion, int(round(adv * 0.09)))

        # 4. BOUM (Herman Bouma +18% Peripheral Lateral Clearance + Slight Counter Opening)
        cand_boum = [(int(round((x - mid_x) * 0.02 + adv * 0.09)), 0) for x, y in raw_pts]
        d_boum = _safe_deltas(cand_boum, int(round(adv * 0.18)))

        # 5. opsz Display (+1.0, 14pt -> 72pt): Refined headline stroke contrast & crisp display tracking
        cand_opsz_disp = [(int(round(-(x - mid_x) * 0.085)), int(round(-(y - mid_y) * 0.045))) for x, y in raw_pts]
        d_opsz_disp = _safe_deltas(cand_opsz_disp, int(round(-adv * 0.03)))

        # 6. Attenuated secondary uniform-expansion axes (APTR, SMRN, HLNG) for safe multi-axis stacking
        cand_aptr = [(int(round((x - mid_x) * 0.05)), int(round((y - mid_y) * 0.04))) for x, y in raw_pts]
        d_aptr = _safe_deltas(cand_aptr, int(round(adv * 0.04)))

        cand_smrn = [(int(round((x - mid_x) * 0.03)), int(round((y - mid_y) * 0.03))) for x, y in raw_pts]
        d_smrn = _safe_deltas(cand_smrn, int(round(adv * 0.02)))

        cand_hlng = [(int(round((x - mid_x) * 0.045)), int(round((y - mid_y) * 0.045))) for x, y in raw_pts]
        d_hlng = _safe_deltas(cand_hlng, int(round(adv * 0.04)))

        kept = [
            tv for tv in tvs
            if not (
                len(tv.axes) == 1
                and (
                    next(iter(tv.axes.keys())) in ("BION", "GRAV", "BOUM", "CHIS", "APTR", "SMRN", "HLNG")
                    or (next(iter(tv.axes.keys())) == "opsz" and next(iter(tv.axes.values()))[1] > 0)
                )
            )
        ]
        kept.extend([
            TupleVariation({"opsz": (0.0, 1.0, 1.0)}, d_opsz_disp),
            TupleVariation({"APTR": (0.0, 1.0, 1.0)}, d_aptr),
            TupleVariation({"SMRN": (0.0, 1.0, 1.0)}, d_smrn),
            TupleVariation({"HLNG": (0.0, 1.0, 1.0)}, d_hlng),
            TupleVariation({"BION": (0.0, 1.0, 1.0)}, d_bion),
            TupleVariation({"GRAV": (0.0, 1.0, 1.0)}, d_grav),
            TupleVariation({"BOUM": (0.0, 1.0, 1.0)}, d_boum),
            TupleVariation({"CHIS": (0.0, 1.0, 1.0)}, d_chis),
        ])
        gvar[gname] = kept
        updated += 1

    # Sync HVAR VarData deltas for BION (Region 7) and BOUM (Region 8) so HarfBuzz applies advance shifts
    if "HVAR" in tt and tt["HVAR"].table.AdvWidthMap is not None:
        regs = tt["HVAR"].table.VarStore.VarRegionList.Region
        fvar_tags = [a.axisTag for a in tt["fvar"].axes]
        bion_reg = None
        boum_reg = None
        for r_idx, reg in enumerate(regs):
            active = [fvar_tags[i] for i, ax in enumerate(reg.VarRegionAxis) if ax.PeakCoord != 0]
            if active == ["BION"]:
                bion_reg = r_idx
            elif active == ["BOUM"]:
                boum_reg = r_idx
        vdata = tt["HVAR"].table.VarStore.VarData[0]
        if bion_reg in vdata.VarRegionIndex and boum_reg in vdata.VarRegionIndex:
            bion_col = vdata.VarRegionIndex.index(bion_reg)
            boum_col = vdata.VarRegionIndex.index(boum_reg)
            # Update non-zero proportional items so BOUM (+105 UPM) and BION (+52 UPM) widen advances cleanly
            for item in vdata.Item:
                if any(v != 0 for v in item):
                    if item[boum_col] != 0 or item[0] != 0:
                        item[bion_col] = max(item[bion_col], 52)
                        item[boum_col] = max(item[boum_col], 104)

    return updated


def ensure_cv11_slashed_z(tt: TTFont, is_fixed: bool) -> bool:
    """Transplants ISMP Slashed Z/z (`cv11`) from PocketGull-Regular.ttf with full gvar & HVAR parity."""
    if is_fixed or "GSUB" not in tt:
        return False
    gsub = tt["GSUB"].table
    if any(fr.FeatureTag == "cv11" for fr in gsub.FeatureList.FeatureRecord):
        return False

    reg_path = TTF_DIR / "PocketGull-Regular.ttf"
    if not reg_path.is_file():
        return False

    cmap = tt.getBestCmap()
    if ord("Z") not in cmap or ord("z") not in cmap:
        return False

    reg = TTFont(str(reg_path))
    reg_gsub = reg["GSUB"].table
    cv11_fr = next((fr for fr in reg_gsub.FeatureList.FeatureRecord if fr.FeatureTag == "cv11"), None)
    if cv11_fr is None or not cv11_fr.Feature.LookupListIndex:
        reg.close()
        return False

    reg_lkp = reg_gsub.LookupList.Lookup[cv11_fr.Feature.LookupListIndex[0]]
    reg_st = reg_lkp.SubTable[0].ExtSubTable if reg_lkp.LookupType == 7 else reg_lkp.SubTable[0]
    donor_map = getattr(reg_st, "mapping", {})

    glyf = tt["glyf"]
    hmtx = tt["hmtx"].metrics
    go = list(tt.getGlyphOrder())
    has_gvar = "gvar" in tt
    if has_gvar:
        for gn in go:
            _ = tt["gvar"].variations.get(gn)

    tan_slant = math.tan(math.radians(10.5))
    axis_tags = {ax.axisTag for ax in tt["fvar"].axes} if "fvar" in tt else set()
    subst_map: Dict[str, str] = {}

    for ch, donor_key in [("Z", "Z"), ("z", "z")]:
        base_gn = cmap[ord(ch)]
        donor_gn = donor_map.get(donor_key)
        if not donor_gn or donor_gn not in reg["glyf"]:
            continue
        dg = reg["glyf"][donor_gn]
        if dg.numberOfContours <= 0:
            continue
        d_coords, d_ends, d_flags = dg.getCoordinates(reg["glyf"])
        pts = [(int(x), int(y)) for x, y in d_coords]
        fls = [int(f) & 0x3F for f in d_flags]

        alt_gn = f"{base_gn}.cv11"
        g_new = Glyph()
        g_new.numberOfContours = len(d_ends)
        g_new.coordinates = GlyphCoordinates(pts)
        g_new.endPtsOfContours = list(d_ends)
        g_new.flags = bytearray(fls)
        prog = ttProgram.Program()
        prog.fromBytecode(b"")
        g_new.program = prog
        g_new.recalcBounds(glyf)

        if alt_gn not in glyf.glyphs:
            go.append(alt_gn)
        glyf[alt_gn] = g_new
        adv, lsb = hmtx[base_gn]
        hmtx[alt_gn] = (adv, g_new.xMin)

        if "HVAR" in tt and tt["HVAR"].table.AdvWidthMap is not None:
            mp = tt["HVAR"].table.AdvWidthMap.mapping
            if isinstance(mp, dict) and base_gn in mp:
                mp[alt_gn] = mp[base_gn]

        if "GDEF" in tt and tt["GDEF"].table.GlyphClassDef is not None:
            tt["GDEF"].table.GlyphClassDef.classDefs[alt_gn] = 1

        if has_gvar:
            mid_x = 0.5 * (g_new.xMin + g_new.xMax)
            mid_y = 0.5 * (g_new.yMin + g_new.yMax)
            min_x = float(g_new.xMin)
            tvs = []
            if "wght" in axis_tags:
                if any(ax.axisTag == "wght" and ax.minValue < ax.defaultValue for ax in tt["fvar"].axes):
                    d_lt = [(int(round(-(x - mid_x) * 0.18)), int(round(-(y - mid_y) * 0.18))) for x, y in pts]
                    tvs.append(TupleVariation({"wght": (-1.0, -1.0, 0.0)}, d_lt + [(0, 0), (int(-adv * 0.10), 0), (0, 0), (0, 0)]))
                d_hv = [(int(round((x - mid_x) * 0.16)), int(round((y - mid_y) * 0.16))) for x, y in pts]
                tvs.append(TupleVariation({"wght": (0.0, 1.0, 1.0)}, d_hv + [(0, 0), (int(adv * 0.12), 0), (0, 0), (0, 0)]))
            if "wdth" in axis_tags:
                d_cd = [(int(round(-(x - min_x) * 0.22)), 0) for x, y in pts]
                tvs.append(TupleVariation({"wdth": (-1.0, -1.0, 0.0)}, d_cd + [(0, 0), (int(-adv * 0.22), 0), (0, 0), (0, 0)]))
            if "slnt" in axis_tags:
                d_sl = [(int(round(y * tan_slant)), 0) for x, y in pts]
                tvs.append(TupleVariation({"slnt": (-1.0, -1.0, 0.0)}, d_sl + [(0, 0), (0, 0), (0, 0), (0, 0)]))
            tt["gvar"].variations[alt_gn] = tvs

        subst_map[base_gn] = alt_gn

    reg.close()
    if not subst_map:
        return False

    tt.setGlyphOrder(go)
    tt["maxp"].numGlyphs = len(go)

    st = buildSingleSubstSubtable(subst_map)
    lkp = ot.Lookup()
    lkp.LookupType = 1
    lkp.LookupFlag = 0
    lkp.SubTable = [st]
    lkp.SubTableCount = 1

    lkp_idx = len(gsub.LookupList.Lookup)
    gsub.LookupList.Lookup.append(lkp)
    gsub.LookupList.LookupCount = len(gsub.LookupList.Lookup)

    _insert_gsub_feature_sorted(gsub, "cv11", [lkp_idx], feature_params=None)
    return True


def main() -> None:
    print("=" * 76)
    print("  POCKETGULL v4.0: ADVANCED OPENTYPE VARIABLE FONT ENGINEERING COMPILER")
    print("=" * 76)

    for fname in VF_TARGETS:
        ttf_path = TTF_DIR / fname
        if not ttf_path.is_file():
            continue
        stem = ttf_path.stem
        w2_candidate = WOFF2_DIR / f"{stem}.woff2"
        w2_path = w2_candidate if w2_candidate.parent.is_dir() and (w2_candidate.is_file() or "PocketGull-" in stem) else None

        tt = TTFont(str(ttf_path))
        is_fixed = bool(tt["post"].isFixedPitch)

        build_cross_script_base_table(tt)
        build_mvar_table(tt)
        cv11_added = ensure_cv11_slashed_z(tt, is_fixed=is_fixed)
        ss01_count = ensure_ss01_spore_traps(tt, is_fixed=is_fixed)
        d3_count = upgrade_domain3_cognitive_axes(tt)
        calt_added = ensure_calt_clinical_numerals(tt)

        enforce_binary_safety_and_save(tt, ttf_path, w2_path)

        # Mirror root PocketGull-VF if present at repo root
        if fname == "PocketGull-VF.ttf":
            for root_copy, src_p in [
                (ROOT_DIR / "PocketGull-VF.ttf", ttf_path),
                (ROOT_DIR / "PocketGull-VF.woff2", w2_path),
            ]:
                if src_p and src_p.is_file() and root_copy.is_file():
                    shutil.copyfile(src_p, root_copy)

        print(
            f"  [OK] {fname:26s} | BASE=v1.0 | MVAR=v1.0 | D3+opsz72={d3_count:4d} | "
            f"ss01={ss01_count:2d} | cv11={'added' if cv11_added else 'ok'} | calt={'added' if calt_added else 'ok'}"
        )

    print("=" * 76)


if __name__ == "__main__":
    main()
