#!/usr/bin/env python3
"""Deterministic Apple Distribution Builder for PocketGull Font Superfamily.

Sources ONLY from the single authoritative foundry root (`fonts/ttf/`), enforces
PocketGull's OpenType security & provenance invariants, stages `.ttf` binaries into
the Swift Package resource bundles (`distribution/apple/swift/`), and emits verified
Apple Configuration Profiles (`.mobileconfig`) for iOS, iPadOS, visionOS, macOS,
and hospital MDM fleets (Apple Business Manager, Jamf Pro, Microsoft Intune).

Usage:
    python distribution/apple/build_apple_bundle.py
    python distribution/apple/build_apple_bundle.py --include-vf --mono-only
"""

from __future__ import annotations

import argparse
import hashlib
import json
import plistlib
import shutil
import subprocess
import sys
import uuid
from pathlib import Path
from typing import Any

from fontTools.ttLib import TTFont

REPO_ROOT = Path(__file__).resolve().parents[2]
FONTS_TTF_DIR = REPO_ROOT / "fonts" / "ttf"
APPLE_DIR = REPO_ROOT / "distribution" / "apple"
SWIFT_CORE_RES = APPLE_DIR / "swift" / "Sources" / "PocketGullClinicalCore" / "Resources"
SWIFT_VF_RES = APPLE_DIR / "swift" / "Sources" / "PocketGullFont" / "Resources"

CLINICAL_STATIC_CUTS = [
    {
        "file": "PocketGull-Regular.ttf",
        "slug": "regular",
        "display_name": "PocketGull Regular",
        "description": "Humanist clinical sans-serif (ISMP disambiguated, Sloan 5:1, 256 Braille cells, SIL OFL 1.1).",
    },
    {
        "file": "PocketGull-Bold.ttf",
        "slug": "bold",
        "display_name": "PocketGull Bold",
        "description": "High-acuity clinical display & Bionic anchor weight (SIL OFL 1.1).",
    },
    {
        "file": "PocketGull-Micro.ttf",
        "slug": "micro",
        "display_name": "PocketGull Micro",
        "description": "Optical micro-size cut tuned for Apple Watch, medication labels, and small HUDs (SIL OFL 1.1).",
    },
    {
        "file": "PocketGullMono-Regular.ttf",
        "slug": "mono-regular",
        "display_name": "PocketGull Mono",
        "description": "Fixed 600 UPM clinical telemetry & Xcode monospace with visible [!] spoofing guards (SIL OFL 1.1).",
    },
]

VARIABLE_CUT = {
    "file": "PocketGull-VF.ttf",
    "slug": "vf",
    "display_name": "PocketGull Variable (16-Axis)",
    "description": "16-axis continuous clinical, optical, and accessibility Variable Font (SIL OFL 1.1).",
}

FORBIDDEN_VM_TABLES = ("fpgm", "prep", "cvt ", "Wasm")


def read_ssot_version() -> str:
    pkg = json.loads((REPO_ROOT / "package.json").read_text(encoding="utf-8"))
    version = str(pkg["version"]).strip()
    if not version:
        raise ValueError("package.json version is empty")
    return version


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def audit_source_ttf(ttf_path: Path) -> dict[str, Any]:
    """Enforce PocketGull provenance, zero-VM security, and OpenType invariants."""
    if not ttf_path.is_file():
        raise FileNotFoundError(f"Missing authoritative font binary: {ttf_path}")

    raw = ttf_path.read_bytes()
    font = TTFont(ttf_path)

    name_table = font["name"]

    def get_name(nid: int) -> str:
        rec = name_table.getName(nid, 3, 1, 0x409) or name_table.getName(nid, 1, 0, 0)
        return rec.toUnicode() if rec else ""

    version_str = get_name(5)
    ps_name = get_name(6)
    glyph_count = len(font.getGlyphOrder())

    if "Version 1.001" in version_str or "Version 2.000" in version_str or "Font Diner" in version_str:
        raise ValueError(f"Rejected deprecated/legacy font metadata in {ttf_path.name}: {version_str}")
    if round(font["head"].fontRevision, 2) < 3.1:
        raise ValueError(f"Rejected head.fontRevision < 3.1 in {ttf_path.name}: {font['head'].fontRevision}")
    if glyph_count < 5500:
        raise ValueError(f"Rejected low glyph count ({glyph_count} < 5500) in {ttf_path.name}")

    for tbl in FORBIDDEN_VM_TABLES:
        if tbl in font:
            raise ValueError(f"Security gate failed: forbidden VM table '{tbl}' in {ttf_path.name}")

    odd_loca = sum(1 for offset in font["loca"].locations if offset % 2 != 0)
    if odd_loca != 0:
        raise ValueError(f"Word alignment failed: {odd_loca} odd loca offsets in {ttf_path.name}")

    glyf = font["glyf"]
    for gname in font.getGlyphOrder():
        g = glyf[gname]
        if g.numberOfContours > 0:
            if getattr(g, "program", None) and len(g.program.getBytecode()) > 0:
                raise ValueError(f"Security gate failed: non-zero instructionLength on '{gname}' in {ttf_path.name}")
            if getattr(g, "flags", None) and any(fl & 0x80 for fl in g.flags):
                raise ValueError(f"OpenType gate failed: reserved bit-7 flag set on '{gname}' in {ttf_path.name}")

    return {
        "file": ttf_path.name,
        "postScriptName": ps_name,
        "version": version_str,
        "fontRevision": round(font["head"].fontRevision, 4),
        "glyphCount": glyph_count,
        "sizeBytes": len(raw),
        "sha256": sha256_bytes(raw),
        "isVariable": "fvar" in font,
        "axisCount": len(font["fvar"].axes) if "fvar" in font else 0,
    }


def deterministic_uuid(seed: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, seed)).upper()


def build_mobileconfig(
    *,
    cuts: list[dict[str, str]],
    version: str,
    profile_slug: str,
    display_name: str,
    description: str,
    output_path: Path,
) -> dict[str, Any]:
    """Generate an Apple Configuration Profile (`com.apple.font`) validated via plistlib."""
    payload_content: list[dict[str, Any]] = []
    embedded_files: list[str] = []

    for cut in cuts:
        ttf_path = FONTS_TTF_DIR / cut["file"]
        raw = ttf_path.read_bytes()
        sub_id = f"app.pocketgull.font.ttf.{cut['slug']}.v{version}"
        payload_content.append(
            {
                "PayloadType": "com.apple.font",
                "PayloadVersion": 1,
                "PayloadIdentifier": sub_id,
                "PayloadUUID": deterministic_uuid(sub_id),
                "PayloadDisplayName": cut["display_name"],
                "PayloadOrganization": "PocketGull LLC",
                "PayloadDescription": cut["description"],
                "Name": cut["file"],
                "Font": raw,
            }
        )
        embedded_files.append(cut["file"])

    root_id = f"app.pocketgull.font.profile.{profile_slug}.v{version}"
    profile: dict[str, Any] = {
        "PayloadType": "Configuration",
        "PayloadVersion": 1,
        "PayloadIdentifier": root_id,
        "PayloadUUID": deterministic_uuid(root_id),
        "PayloadDisplayName": display_name,
        "PayloadOrganization": "PocketGull LLC (SIL OFL 1.1)",
        "PayloadDescription": description,
        "PayloadRemovalDisallowed": False,
        "PayloadContent": payload_content,
    }

    xml_bytes = plistlib.dumps(profile, fmt=plistlib.FMT_XML, sort_keys=True)
    # Round-trip verify XML validity immediately before writing to disk
    parsed = plistlib.loads(xml_bytes)
    assert len(parsed["PayloadContent"]) == len(cuts), "Payload count mismatch after plist round-trip"

    output_path.write_bytes(xml_bytes)
    return {
        "path": str(output_path.relative_to(REPO_ROOT)).replace("\\", "/"),
        "payloadIdentifier": root_id,
        "payloadUUID": profile["PayloadUUID"],
        "embeddedFonts": embedded_files,
        "sizeBytes": len(xml_bytes),
        "sha256": sha256_bytes(xml_bytes),
    }


def sync_swift_resources() -> None:
    """Copy audited v4.0.0 TrueType binaries into Swift Package resource directories."""
    SWIFT_CORE_RES.mkdir(parents=True, exist_ok=True)
    SWIFT_VF_RES.mkdir(parents=True, exist_ok=True)

    for cut in CLINICAL_STATIC_CUTS:
        src = FONTS_TTF_DIR / cut["file"]
        dst = SWIFT_CORE_RES / cut["file"]
        shutil.copy2(src, dst)

    shutil.copy2(FONTS_TTF_DIR / VARIABLE_CUT["file"], SWIFT_VF_RES / VARIABLE_CUT["file"])


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Apple SPM resources and .mobileconfig profiles for PocketGull.")
    parser.add_argument("--include-vf", action="store_true", help="Also emit PocketGull-Full-VF.mobileconfig including the 17.4 MB VF.")
    parser.add_argument("--mono-only", action="store_true", help="Also emit ultra-lean PocketGull-Mono.mobileconfig for strict Intune size caps.")
    parser.add_argument("--no-swift-sync", action="store_true", help="Skip copying TTF binaries into Swift Package Resources.")
    parser.add_argument(
        "--sign-identity",
        default=None,
        help="macOS only: Developer ID or MDM certificate CN passed to `security cms -S` to emit a verified signed profile.",
    )
    args = parser.parse_args()

    version = read_ssot_version()
    all_cuts = CLINICAL_STATIC_CUTS + [VARIABLE_CUT]
    audited: list[dict[str, Any]] = []

    print(f"[PocketGull Apple Builder] Auditing 5 authoritative v{version} TrueType binaries...")
    for cut in all_cuts:
        meta = audit_source_ttf(FONTS_TTF_DIR / cut["file"])
        audited.append(meta)
        print(f"  PASS {meta['file']} ({meta['postScriptName']}, {meta['glyphCount']} glyphs, sha256={meta['sha256'][:12]}...)")

    if not args.no_swift_sync:
        sync_swift_resources()
        print("[PocketGull Apple Builder] Synced 4 static cuts -> Swift PocketGullClinicalCore & 1 VF -> Swift PocketGullFont.")

    profiles: list[dict[str, Any]] = []
    profiles.append(
        build_mobileconfig(
            cuts=CLINICAL_STATIC_CUTS,
            version=version,
            profile_slug="clinical",
            display_name=f"PocketGull Clinical Font Superfamily (v{version})",
            description=(
                f"Font-only profile (com.apple.font, zero network/VPN/MDM access, 1-tap removable). "
                f"Installs PocketGull v{version} (Regular, Bold, Micro, and fixed 600 UPM Mono) system-wide "
                "for Pages, Keynote, Mail, Safari, and clinical iOS/iPadOS/visionOS/macOS apps. "
                "Unsigned open-source build unless signed by your hospital MDM or PocketGull LLC. "
                "Passive optometric legibility only (non-SaMD). SIL OFL 1.1."
            ),
            output_path=APPLE_DIR / "PocketGull.mobileconfig",
        )
    )

    if args.mono_only:
        profiles.append(
            build_mobileconfig(
                cuts=[CLINICAL_STATIC_CUTS[3]],
                version=version,
                profile_slug="mono",
                display_name=f"PocketGull Mono Telemetry Font (v{version})",
                description=(
                    f"Ultra-lean Intune/MDM profile installing PocketGullMono-Regular v{version} "
                    "(fixed 600 UPM pitch, ISMP slashed zero, visible [!] spoofing guard). SIL OFL 1.1."
                ),
                output_path=APPLE_DIR / "PocketGull-Mono.mobileconfig",
            )
        )

    if args.include_vf:
        profiles.append(
            build_mobileconfig(
                cuts=all_cuts,
                version=version,
                profile_slug="full-vf",
                display_name=f"PocketGull Clinical + 16-Axis Variable Superfamily (v{version})",
                description=(
                    f"Installs all 4 static clinical cuts plus the 16-axis PocketGull-VF v{version} master. "
                    "SIL OFL 1.1."
                ),
                output_path=APPLE_DIR / "PocketGull-Full-VF.mobileconfig",
            )
        )

    manifest = {
        "schemaVersion": "1.0.0",
        "packageVersion": version,
        "license": "OFL-1.1",
        "codeLicense": "Apache-2.0",
        "zeroReservedFontNames": True,
        "fonts": audited,
        "profiles": profiles,
    }
    manifest_path = APPLE_DIR / "apple-bundle-manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    for prof in profiles:
        mb = prof["sizeBytes"] / (1024 * 1024)
        print(f"  EMIT {prof['path']} ({mb:.2f} MB, UUID={prof['payloadUUID']})")
        if args.sign_identity:
            unsigned_path = REPO_ROOT / prof["path"]
            signed_path = unsigned_path.with_name(unsigned_path.stem + "-Signed.mobileconfig")
            subprocess.run(
                ["security", "cms", "-S", "-N", args.sign_identity, "-i", str(unsigned_path), "-o", str(signed_path)],
                check=True,
            )
            print(f"  SIGN {signed_path.relative_to(REPO_ROOT)} (identity={args.sign_identity})")
    print(f"[PocketGull Apple Builder] Wrote {manifest_path.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
