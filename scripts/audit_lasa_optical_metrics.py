#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 PocketGull LLC
"""Reproducible NIH/FDA/ISMP LASA String, Rendered-Bitmap & Asset-Size Auditor.

Measures:
  1. Exact lowercase and case-sensitive Levenshtein distance & similarity.
  2. Case-envelope Hamming delta: positional upper/lower mismatch + length delta.
  3. Vertical font proportions (xHeight/UPEM, capHeight/UPEM, cap/x ratio).
  4. Rendered-glyph ink divergence (1 - IoU) at 64 px on a shared baseline canvas:
       - Full word (sharp) + horizontal advance-width delta (exposes shift bias)
       - Isolated differing segment only (removes identical-suffix shift bias)
       - Full word with 3 px Gaussian blur (simulated low-acuity viewing)
  5. Single-glyph / bigram confusable matrix (0/O, l/1, I/l, I/1, rn/m) at 64 px,
     16 px, and 64 px with 3 px Gaussian blur.
  6. Actual on-disk TTF/WOFF2 byte sizes and theoretical 64/384 kbps transfer times.

NOTE: Rendered pixel metrics are exploratory typographic diagnostics ONLY.
They do NOT constitute human-factors validation, clinical safety certification,
or Software as a Medical Device (SaMD) efficacy claims.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFilter, ImageFont

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT_DIR = Path(__file__).resolve().parent.parent
TTF_DIR = ROOT_DIR / "fonts" / "ttf"
WOFF2_DIR = ROOT_DIR / "fonts" / "woff2"
OUT_JSON = ROOT_DIR / "documentation" / "research" / "lasa_optical_metrics.json"

# (drug_a, drug_b, seg_a, seg_b, category, hazard, in_exec_synthesis)
LASA_PAIRS = [
    ("vinBLAStine", "vinCRIStine", "BLAS", "CRIS", "Oncology / Cytotoxic", "Extravasation vs fatal intrathecal neurotoxicity", True),
    ("hydrOXYzine", "hydrALAZINE", "OXY", "ALAZI", "Antihistamine vs Antihypertensive", "Sedation vs severe hypotension", True),
    ("predniSONE", "prednisoLONE", "SONE", "soLONE", "Corticosteroid", "Formulation / hepatic conversion difference", True),
    ("ceFAZolin", "cefTRIAXone", "FAZ", "fTRIAX", "Cephalosporin", "Spectrum / CNS penetration mismatch", True),
    ("EPINEPHrine", "ePHEDrine", "EPINEPH", "ePHED", "Vasopressor / Resuscitation", "Substantial potency / hemodynamic difference", True),
    ("cloNIDine", "clonazePAM", "NIDine", "nazePAM", "Alpha-2 Agonist vs Benzodiazepine (non-FDA pair)", "Hypotension vs CNS/respiratory depression", False),
    ("buPROPion", "busPIRone", "PROP", "sPIR", "Antidepressant vs Anxiolytic", "Seizure threshold vs ineffective anxiolysis", False),
    ("DOPamine", "DOBUTamine", "DOP", "DOBUT", "Inotrope / Vasopressor", "Receptor-profile hemodynamic mismatch", False),
    ("HYDROmorphone", "morphine", "HYDROmorph", "morph", "High-Alert Opioid", "Approx. 5x-7x parenteral potency difference", True),
    ("chlorproMAZINE", "chlorproPAMIDE", "MAZINE", "PAMIDE", "Antipsychotic vs Antidiabetic", "Extrapyramidal effects vs severe hypoglycemia", True),
]

CONFUSABLE_PAIRS = [
    ("0", "O"),
    ("l", "1"),
    ("I", "l"),
    ("I", "1"),
    ("rn", "m"),
]

SYSTEM_BASELINES = [
    ("Arial", Path(r"C:\Windows\Fonts\arial.ttf")),
    ("DejaVu Sans", Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")),
    ("Liberation Sans", Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf")),
    ("Arial (macOS)", Path("/System/Library/Fonts/Supplemental/Arial.ttf")),
]


def levenshtein(a: str, b: str) -> int:
    dp = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        prev = dp[0]
        dp[0] = i
        for j, cb in enumerate(b, start=1):
            cur = dp[j]
            dp[j] = min(dp[j] + 1, dp[j - 1] + 1, prev + (0 if ca == cb else 1))
            prev = cur
    return dp[-1]


def case_envelope_metrics(a: str, b: str) -> dict[str, Any]:
    len_diff = abs(len(a) - len(b))
    case_diff = sum(1 for x, y in zip(a, b) if x.isupper() != y.isupper())
    max_len = max(len(a), len(b))
    return {
        "len_a": len(a),
        "len_b": len(b),
        "len_diff": len_diff,
        "case_diff_overlap": case_diff,
        "case_envelope_delta_pct": round((case_diff + len_diff) / max_len * 100.0, 1),
    }


def render_ink_pair(text_a: str, text_b: str, font_path: Path, px_size: int, blur: float = 0.0) -> tuple[list[float], list[float]]:
    font = ImageFont.truetype(str(font_path), px_size)
    ascent, descent = font.getmetrics()
    pad = max(8, px_size // 8)
    ba = font.getbbox(text_a, anchor="ls")
    bb = font.getbbox(text_b, anchor="ls")
    min_x = min(ba[0], bb[0], 0)
    max_x = max(ba[2], bb[2], 1)
    width = int(max_x - min_x + 2 * pad)
    height = int(ascent + descent + 2 * pad)
    origin_x = pad - min_x
    baseline_y = pad + ascent

    def _draw(s: str) -> list[float]:
        img = Image.new("L", (width, height), 0)
        draw = ImageDraw.Draw(img)
        draw.text((origin_x, baseline_y), s, fill=255, font=font, anchor="ls")
        if blur > 0.0:
            img = img.filter(ImageFilter.GaussianBlur(blur))
        data_fn = getattr(img, "get_flattened_data", img.getdata)
        return [v / 255.0 for v in data_fn()]

    return _draw(text_a), _draw(text_b)


def ink_divergence_pct(text_a: str, text_b: str, font_path: Path, px_size: int = 64, blur: float = 0.0) -> float:
    a, b = render_ink_pair(text_a, text_b, font_path, px_size, blur=blur)
    inter = 0.0
    union = 0.0
    for va, vb in zip(a, b):
        if va <= vb:
            inter += va
            union += vb
        else:
            inter += vb
            union += va
    if union == 0.0:
        return 0.0
    return round((1.0 - inter / union) * 100.0, 1)


def find_baseline() -> tuple[str, Path] | None:
    for label, p in SYSTEM_BASELINES:
        if p.is_file():
            return label, p
    return None


def measure_asset_sizes() -> dict[str, Any]:
    assets = {}
    for label, stem in [
        ("PocketGull-Regular", "PocketGull-Regular"),
        ("PocketGullMono-Regular", "PocketGullMono-Regular"),
        ("PocketGull-VF", "PocketGull-VF"),
    ]:
        ttf = TTF_DIR / f"{stem}.ttf"
        woff2 = WOFF2_DIR / f"{stem}.woff2"
        ttf_b = ttf.stat().st_size if ttf.is_file() else None
        woff2_b = woff2.stat().st_size if woff2.is_file() else None
        assets[label] = {
            "ttf_bytes": ttf_b,
            "woff2_bytes": woff2_b,
            "woff2_kb": round(woff2_b / 1024.0, 1) if woff2_b is not None else None,
            "latency_2g_64kbps_s": round((woff2_b * 8) / 64000.0, 2) if woff2_b is not None else None,
            "latency_3g_384kbps_s": round((woff2_b * 8) / 384000.0, 2) if woff2_b is not None else None,
        }
    return assets


def main() -> int:
    fonts: list[tuple[str, Path]] = []
    for label, fn in [
        ("PocketGull-Regular", TTF_DIR / "PocketGull-Regular.ttf"),
        ("PocketGullMono-Regular", TTF_DIR / "PocketGullMono-Regular.ttf"),
    ]:
        if fn.is_file():
            fonts.append((label, fn))
    baseline = find_baseline()
    if baseline:
        fonts.append(baseline)

    font_meta = {}
    for label, path in fonts:
        tt = TTFont(str(path))
        upem = tt["head"].unitsPerEm
        os2 = tt["OS/2"]
        xh = getattr(os2, "sxHeight", 0)
        ch = getattr(os2, "sCapHeight", 0)
        font_meta[label] = {
            "file": path.name,
            "version": tt["name"].getDebugName(5) or "unknown",
            "cmap_count": len(tt.getBestCmap() or {}),
            "upem": upem,
            "x_height_ratio": round(xh / upem, 3) if upem else None,
            "cap_height_ratio": round(ch / upem, 3) if upem else None,
            "cap_to_x_ratio": round(ch / xh, 2) if xh else None,
        }

    pair_rows: list[dict[str, Any]] = []
    for a, b, sa, sb, cat, hazard, in_exec in LASA_PAIRS:
        la, lb = a.lower(), b.lower()
        sla, slb = sa.lower(), sb.lower()
        max_len = max(len(a), len(b))
        lev_lc = levenshtein(la, lb)
        lev_tm = levenshtein(a, b)
        row: dict[str, Any] = {
            "drug_a": a,
            "drug_b": b,
            "seg_a": sa,
            "seg_b": sb,
            "category": cat,
            "clinical_hazard": hazard,
            "in_executive_synthesis": in_exec,
            "lowercase_lev_dist": lev_lc,
            "lowercase_lev_sim_pct": round((1.0 - lev_lc / max_len) * 100.0, 1),
            "tallman_lev_dist": lev_tm,
            "tallman_lev_sim_pct": round((1.0 - lev_tm / max_len) * 100.0, 1),
            "case_envelope": case_envelope_metrics(a, b),
            "raster_64px": {},
        }
        for label, fpath in fonts:
            pil_f = ImageFont.truetype(str(fpath), 64)
            dw_lc = round(pil_f.getlength(la) - pil_f.getlength(lb), 1)
            dw_tm = round(pil_f.getlength(a) - pil_f.getlength(b), 1)
            full_lc = ink_divergence_pct(la, lb, fpath, 64, blur=0.0)
            full_tm = ink_divergence_pct(a, b, fpath, 64, blur=0.0)
            seg_lc = ink_divergence_pct(sla, slb, fpath, 64, blur=0.0)
            seg_tm = ink_divergence_pct(sa, sb, fpath, 64, blur=0.0)
            blur_lc = ink_divergence_pct(la, lb, fpath, 64, blur=3.0)
            blur_tm = ink_divergence_pct(a, b, fpath, 64, blur=3.0)
            row["raster_64px"][label] = {
                "width_delta_lc_px": dw_lc,
                "width_delta_tm_px": dw_tm,
                "lowercase_ink_divergence_pct": full_lc,
                "tallman_ink_divergence_pct": full_tm,
                "tallman_delta_pp": round(full_tm - full_lc, 1),
                "segment_lc_div_pct": seg_lc,
                "segment_tm_div_pct": seg_tm,
                "blur3_lc_div_pct": blur_lc,
                "blur3_tm_div_pct": blur_tm,
            }
        pair_rows.append(row)

    confusables: list[dict[str, Any]] = []
    for ca, cb in CONFUSABLE_PAIRS:
        item: dict[str, Any] = {"a": ca, "b": cb, "raster": {}}
        for label, fpath in fonts:
            pil_f = ImageFont.truetype(str(fpath), 64)
            item["raster"][label] = {
                "adv_a_px": round(pil_f.getlength(ca), 1),
                "adv_b_px": round(pil_f.getlength(cb), 1),
                "64px_divergence_pct": ink_divergence_pct(ca, cb, fpath, 64, 0.0),
                "16px_divergence_pct": ink_divergence_pct(ca, cb, fpath, 16, 0.0),
                "blur3_64px_divergence_pct": ink_divergence_pct(ca, cb, fpath, 64, 3.0),
            }
        confusables.append(item)

    def _mean(vals: list[float]) -> float:
        return round(sum(vals) / len(vals), 1) if vals else 0.0

    def _build_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
        s: dict[str, Any] = {
            "count": len(rows),
            "mean_lowercase_lev_sim_pct": _mean([r["lowercase_lev_sim_pct"] for r in rows]),
            "mean_case_envelope_delta_pct": _mean([r["case_envelope"]["case_envelope_delta_pct"] for r in rows]),
            "raster_64px": {},
        }
        for label, _ in fonts:
            s["raster_64px"][label] = {
                "mean_lowercase_div_pct": _mean([r["raster_64px"][label]["lowercase_ink_divergence_pct"] for r in rows]),
                "mean_tallman_div_pct": _mean([r["raster_64px"][label]["tallman_ink_divergence_pct"] for r in rows]),
                "mean_tallman_delta_pp": _mean([r["raster_64px"][label]["tallman_delta_pp"] for r in rows]),
                "mean_segment_tm_div_pct": _mean([r["raster_64px"][label]["segment_tm_div_pct"] for r in rows]),
                "mean_blur3_lc_div_pct": _mean([r["raster_64px"][label]["blur3_lc_div_pct"] for r in rows]),
                "mean_blur3_tm_div_pct": _mean([r["raster_64px"][label]["blur3_tm_div_pct"] for r in rows]),
            }
        return s

    exec_rows = [r for r in pair_rows if r["in_executive_synthesis"]]
    payload = {
        "methodology": {
            "metric": "Baseline-aligned grayscale weighted ink divergence: (1 - IoU) * 100%",
            "render_size_px": 64,
            "blur_sigma_px": 3.0,
            "confusable_sizes_px": [64, 16],
            "pillow_version": __import__("PIL").__version__,
            "caveat": "Exploratory typographic diagnostic only; not human-factors validation or SaMD efficacy evidence.",
        },
        "fonts": font_meta,
        "assets": measure_asset_sizes(),
        "summary_10_pairs": _build_summary(pair_rows),
        "summary_7_exec_pairs": _build_summary(exec_rows),
        "pairs": pair_rows,
        "confusables": confusables,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"OK: wrote {OUT_JSON}")
    print("7-pair summary:", json.dumps(payload["summary_7_exec_pairs"]["raster_64px"], indent=2))
    print("10-pair summary:", json.dumps(payload["summary_10_pairs"]["raster_64px"], indent=2))
    print("assets:", json.dumps(payload["assets"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
