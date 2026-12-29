#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 PocketGull LLC
"""Reproducible NIH/FDA/ISMP LASA String & Rendered-Bitmap Optical Auditor.

Measures:
  1. Exact lowercase and case-sensitive Levenshtein distance & similarity.
  2. Case-envelope Hamming delta: positional upper/lower mismatch + length delta.
  3. Rendered-glyph ink divergence (1 - IoU) on a shared baseline canvas using
     Pillow/FreeType for PocketGull-Regular, PocketGullMono-Regular, and an
     installed system sans-serif baseline (e.g. Arial / DejaVu Sans).
  4. Single-glyph / bigram confusable matrix (0/O, l/1, I/l, I/1, rn/m).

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
from PIL import Image, ImageDraw, ImageFont

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT_DIR = Path(__file__).resolve().parent.parent
TTF_DIR = ROOT_DIR / "fonts" / "ttf"
OUT_JSON = ROOT_DIR / "documentation" / "research" / "lasa_optical_metrics.json"

# 10 high-alert LASA pairs (subset of 7 used in Executive Biomedical Research Synthesis)
LASA_PAIRS = [
    ("vinBLAStine", "vinCRIStine", "Oncology / Cytotoxic", "Extravasation vs fatal intrathecal neurotoxicity", True),
    ("hydrOXYzine", "hydrALAZINE", "Antihistamine vs Antihypertensive", "Sedation vs severe hypotension", True),
    ("predniSONE", "prednisoLONE", "Corticosteroid", "Formulation / hepatic conversion difference", True),
    ("ceFAZolin", "cefTRIAXone", "Cephalosporin", "Spectrum / CNS penetration mismatch", True),
    ("EPINEPHrine", "ePHEDrine", "Vasopressor / Resuscitation", "Substantial potency / hemodynamic difference", True),
    ("cloNIDine", "clonazePAM", "Alpha-2 Agonist vs Benzodiazepine", "Hypotension vs CNS/respiratory depression", False),
    ("buPROPion", "busPIRone", "Antidepressant vs Anxiolytic", "Seizure threshold vs ineffective anxiolysis", False),
    ("dopAMINE", "dobutAMINE", "Inotrope / Vasopressor", "Receptor-profile hemodynamic mismatch", False),
    ("HYDROmorphone", "morphine", "High-Alert Opioid", "Approx. 5x-7x parenteral potency difference", True),
    ("chlorproMAZINE", "chlorproPAMIDE", "Antipsychotic vs Antidiabetic", "Extrapyramidal effects vs severe hypoglycemia", True),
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
    """Exact case-mask delta matching (delta_case + delta_length) / max(L_A, L_B)."""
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


def render_ink_pair(text_a: str, text_b: str, font_path: Path, px_size: int) -> tuple[list[float], list[float]]:
    """Render two strings onto identical baseline-aligned grayscale canvases (ink in [0, 1])."""
    font = ImageFont.truetype(str(font_path), px_size)
    ascent, descent = font.getmetrics()
    pad = max(4, px_size // 8)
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
        data_fn = getattr(img, "get_flattened_data", img.getdata)
        return [v / 255.0 for v in data_fn()]

    return _draw(text_a), _draw(text_b)


def ink_divergence_pct(text_a: str, text_b: str, font_path: Path, px_size: int = 64) -> dict[str, float]:
    """Compute weighted Jaccard / IoU and ink divergence (1 - IoU) * 100%."""
    a, b = render_ink_pair(text_a, text_b, font_path, px_size)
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
        return {"ink_iou_pct": 100.0, "ink_divergence_pct": 0.0}
    iou = inter / union
    return {
        "ink_iou_pct": round(iou * 100.0, 1),
        "ink_divergence_pct": round((1.0 - iou) * 100.0, 1),
    }


def find_baseline() -> tuple[str, Path] | None:
    for label, p in SYSTEM_BASELINES:
        if p.is_file():
            return label, p
    return None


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
        font_meta[label] = {
            "file": path.name,
            "version": tt["name"].getDebugName(5) or "unknown",
            "cmap_count": len(tt.getBestCmap() or {}),
        }

    pair_rows: list[dict[str, Any]] = []
    for a, b, cat, hazard, in_exec in LASA_PAIRS:
        la, lb = a.lower(), b.lower()
        max_len = max(len(a), len(b))
        lev_lc = levenshtein(la, lb)
        lev_tm = levenshtein(a, b)
        row: dict[str, Any] = {
            "drug_a": a,
            "drug_b": b,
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
            lc_m = ink_divergence_pct(la, lb, fpath, px_size=64)
            tm_m = ink_divergence_pct(a, b, fpath, px_size=64)
            row["raster_64px"][label] = {
                "lowercase_ink_divergence_pct": lc_m["ink_divergence_pct"],
                "tallman_ink_divergence_pct": tm_m["ink_divergence_pct"],
                "tallman_delta_pp": round(tm_m["ink_divergence_pct"] - lc_m["ink_divergence_pct"], 1),
            }
        pair_rows.append(row)

    confusables: list[dict[str, Any]] = []
    for ca, cb in CONFUSABLE_PAIRS:
        item: dict[str, Any] = {"a": ca, "b": cb, "raster": {}}
        for label, fpath in fonts:
            item["raster"][label] = {
                "64px_divergence_pct": ink_divergence_pct(ca, cb, fpath, 64)["ink_divergence_pct"],
                "16px_divergence_pct": ink_divergence_pct(ca, cb, fpath, 16)["ink_divergence_pct"],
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
            }
        return s

    exec_rows = [r for r in pair_rows if r["in_executive_synthesis"]]
    payload = {
        "methodology": {
            "metric": "Baseline-aligned grayscale weighted ink divergence: (1 - IoU) * 100%",
            "render_size_px": 64,
            "confusable_sizes_px": [64, 16],
            "pillow_version": __import__("PIL").__version__,
            "caveat": "Exploratory typographic diagnostic only; not human-factors validation or SaMD efficacy evidence.",
        },
        "fonts": font_meta,
        "summary_10_pairs": _build_summary(pair_rows),
        "summary_7_exec_pairs": _build_summary(exec_rows),
        "pairs": pair_rows,
        "confusables": confusables,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print("=== LASA 10-PAIR EMPIRICAL AUDIT ===")
    for r in pair_rows:
        pg = r["raster_64px"].get("PocketGull-Regular", {})
        ar = r["raster_64px"].get(baseline[0], {}) if baseline else {}
        print(
            f"  {r['drug_a']:14s} vs {r['drug_b']:14s} | lc_lev_sim={r['lowercase_lev_sim_pct']:5.1f}% "
            f"| case_env={r['case_envelope']['case_envelope_delta_pct']:4.1f}% "
            f"| PG_lc={pg.get('lowercase_ink_divergence_pct',0):4.1f}% PG_tm={pg.get('tallman_ink_divergence_pct',0):4.1f}% "
            f"| {baseline[0] if baseline else 'N/A'}_tm={ar.get('tallman_ink_divergence_pct',0):4.1f}%"
        )
    print("\nSummary (7 exec pairs):", json.dumps(payload["summary_7_exec_pairs"], indent=2))
    print("\nSummary (10 pairs):", json.dumps(payload["summary_10_pairs"], indent=2))
    print("\nConfusables (64px / 16px divergence %):")
    for c in confusables:
        parts = [f"{lbl}={v['64px_divergence_pct']}%/{v['16px_divergence_pct']}%" for lbl, v in c["raster"].items()]
        print(f"  {c['a']:2s} vs {c['b']:2s} | " + " | ".join(parts))
    print(f"\nSaved: {OUT_JSON}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
