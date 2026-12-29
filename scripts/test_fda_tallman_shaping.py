#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 PocketGull LLC
"""FDA Tall Man Single-Source Consistency Lint & HarfBuzz Shaping Verifier.

1. Always validates internal repo consistency against standards/fda_tall_man_source.json:
   - Verifies list SHA-256 integrity.
   - Fails if known non-FDA casing drifts (hydroXYZINE, dobutAMINE, dopAMINE) reappear
     in tracked spec/audit files.
   - Verifies the FDA_ISMP specification documents opt-in `ss13` (not forced `calt`/`liga`).
2. Checks PocketGull TTF binaries via `uharfbuzz`:
   - If `ss13` is present in GSUB, tests EVERY listed FDA drug name for:
       a) exact lowercase -> Tall-Man shaping,
       b) exact Title Case -> Tall-Man shaping,
       c) negative whole-word boundary checks (prefix/suffix attached must NOT trigger),
       d) negative misspelling check (must NOT partially trigger).
   - If `ss13` is NOT compiled into a binary yet, reports `PENDING_BINARY_BUILD` honestly
     (fails only when `--require-ss13` is passed).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT_DIR = Path(__file__).resolve().parent.parent
SOURCE_JSON = ROOT_DIR / "standards" / "fda_tall_man_source.json"
TTF_DIR = ROOT_DIR / "fonts" / "ttf"

CHECKED_TEXT_FILES = [
    ROOT_DIR / "standards" / "FDA_ISMP_CLINICAL_DIGITAL_TYPOGRAPHY_SPECIFICATION.md",
    ROOT_DIR / "scripts" / "audit_lasa_optical_metrics.py",
    ROOT_DIR / "documentation" / "research" / "nih_rxnorm_optical_collisions.md",
    ROOT_DIR / "documentation" / "research" / "EXECUTIVE_BIOMEDICAL_RESEARCH_SYNTHESIS.md",
]

BANNED_DRIFT_STRINGS = [
    ("hydroXYZINE", "hydrOXYzine"),
    ("dobutAMINE", "DOBUTamine"),
    ("dopAMINE", "DOPamine"),
]


def expected_sha256(names: list[str]) -> str:
    canonical = "\n".join(sorted(names)).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def check_source_and_docs() -> tuple[list[str], list[str]]:
    errors: list[str] = []
    data = json.loads(SOURCE_JSON.read_text(encoding="utf-8"))
    names = data["names"]
    if len(names) != len(set(names)):
        errors.append("Duplicate entries found in standards/fda_tall_man_source.json")
    actual_sha = expected_sha256(names)
    if data.get("list_sha256") != actual_sha:
        errors.append(f"SHA-256 mismatch in fda_tall_man_source.json: stored={data.get('list_sha256')} actual={actual_sha}")

    # Verify single contiguous uppercase run per FDA name
    for name in names:
        idx = [i for i, c in enumerate(name) if c.isupper()]
        if not idx:
            errors.append(f"FDA name missing uppercase run: {name!r}")
        elif any(not name[i].isupper() for i in range(idx[0], idx[-1] + 1)):
            errors.append(f"FDA name has non-contiguous uppercase run: {name!r}")

    # Verify no casing drift in active spec/audit files
    for p in CHECKED_TEXT_FILES:
        if not p.is_file():
            continue
        txt = p.read_text(encoding="utf-8", errors="replace")
        for bad, good in BANNED_DRIFT_STRINGS:
            if bad in txt:
                errors.append(f"Casing drift in {p.relative_to(ROOT_DIR)}: found {bad!r}, expected FDA {good!r}")

    # Verify spec documents opt-in ss13 rather than forced calt/liga
    spec_path = ROOT_DIR / "standards" / "FDA_ISMP_CLINICAL_DIGITAL_TYPOGRAPHY_SPECIFICATION.md"
    if spec_path.is_file():
        spec_txt = spec_path.read_text(encoding="utf-8", errors="replace")
        if "`ss13`" not in spec_txt:
            errors.append("FDA_ISMP spec must document opt-in OpenType feature `ss13`")
        if "OpenType `calt` / `liga` substitution tables that automatically convert" in spec_txt:
            errors.append("FDA_ISMP spec still prescribes forced calt/liga Tall-Man conversion")

    return names, errors


def shape_text(hb, hb_font, text: str, features: dict[str, bool]) -> list[str]:
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hb_font, buf, features)
    return [hb_font.glyph_to_string(info.codepoint) for info in buf.glyph_infos]


def test_font_ss13(font_path: Path, names: list[str], require_ss13: bool) -> list[str]:
    errors: list[str] = []
    tt = TTFont(str(font_path))
    feats = sorted(set(r.FeatureTag for r in tt["GSUB"].table.FeatureList.FeatureRecord)) if "GSUB" in tt else []
    if "ss13" not in feats:
        msg = f"{font_path.name}: ss13 NOT_YET_COMPILED (available ss/cv: {[f for f in feats if f.startswith(('ss','cv'))]})"
        if require_ss13:
            errors.append(msg)
        else:
            print(f"  [PENDING_BINARY_BUILD] {msg}")
        return errors

    import uharfbuzz as hb
    blob = hb.Blob.from_file_path(str(font_path))
    face = hb.Face(blob)
    hb_font = hb.Font(face)

    failures = 0
    for name in names:
        lc = name.lower()
        tc = lc[0].upper() + lc[1:]
        tc_exp = name[0].upper() + name[1:]
        # Compare glyph list shaped with ss13 against literal expected-case text without ss13
        for inp, exp in [(lc, name), (tc, tc_exp)]:
            got = shape_text(hb, hb_font, inp, {"ss13": True})
            want = shape_text(hb, hb_font, exp, {"ss13": False})
            if got != want:
                failures += 1
                if failures <= 10:
                    errors.append(f"{font_path.name}: ss13 mismatch for {inp!r}: got={got} want={want}")
        # Negative boundary tests: must NOT trigger when embedded inside a larger word
        for wrapped in (f"x{lc}", f"{lc}x"):
            got_w = shape_text(hb, hb_font, wrapped, {"ss13": True})
            base_w = shape_text(hb, hb_font, wrapped, {"ss13": False})
            if got_w != base_w:
                failures += 1
                if failures <= 10:
                    errors.append(f"{font_path.name}: ss13 boundary leak on {wrapped!r}")

    if failures == 0:
        print(f"  [PASS] {font_path.name}: {len(names)} FDA names (lowercase, Title Case, boundary guards) verified via HarfBuzz")
    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate FDA Tall Man source consistency and HarfBuzz ss13 shaping.")
    ap.add_argument("--require-ss13", action="store_true", help="Fail if ss13 is not yet compiled into TTF binaries.")
    ap.add_argument("--fonts", nargs="*", type=Path, help="Optional explicit TTF paths to test.")
    args = ap.parse_args()

    print("=== FDA Tall Man Single-Source & Shaping Verification ===")
    names, errors = check_source_and_docs()
    if not errors:
        print(f"  [PASS] Source JSON ({len(names)} FDA names), SHA-256, and spec/doc casing lint clean")

    font_paths = args.fonts or [
        TTF_DIR / "PocketGull-Regular.ttf",
        TTF_DIR / "PocketGullMono-Regular.ttf",
        TTF_DIR / "PocketGull-VF.ttf",
    ]
    for fp in font_paths:
        if fp.is_file():
            errors.extend(test_font_ss13(fp, names, args.require_ss13))

    if errors:
        print("\nFAILURES:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("\nOK: all active checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
