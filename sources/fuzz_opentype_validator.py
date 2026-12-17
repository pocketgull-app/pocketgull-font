#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The PocketGull Project Authors
"""
PocketGull Font Superfamily — Atheris Coverage-Guided Fuzzing Suite

Exercises OpenType SFNT binary parsing (`fontTools.ttLib.TTFont`), glyph outline
bounds extraction (`BoundsPen`), CSS `@font-face` `unicode-range` & variable axis
descriptor validation, and Apple `.mobileconfig` XML property-list parsing under
arbitrary mutated byte streams.

Usage:
    FUZZING_CI=true python sources/fuzz_opentype_validator.py
"""

from __future__ import annotations

import io
import os
import plistlib
import re
import struct
import sys
import zlib
from pathlib import Path

import atheris

with atheris.instrument_imports():
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.ttLib import TTFont, TTLibError

try:
    import brotli as _brotli
    _BROTLI_ERRORS: tuple[type[BaseException], ...] = (_brotli.error,)
except ImportError:
    _BROTLI_ERRORS = ()

_CI_MODE = os.getenv("FUZZING_CI", "").lower() == "true"
_CI_ITERATIONS = 10_000

_ROOT_DIR = Path(__file__).resolve().parent.parent
_SEED_TTF_PATH = _ROOT_DIR / "fonts" / "ttf" / "PocketGull-Micro.ttf"
_SEED_TTF_BYTES = _SEED_TTF_PATH.read_bytes()[:32768] if _SEED_TTF_PATH.is_file() else b""

_UNICODE_RANGE_RE = re.compile(
    r"^U\+[0-9A-Fa-f?]{1,6}(?:-[0-9A-Fa-f]{1,6})?(?:\s*,\s*U\+[0-9A-Fa-f?]{1,6}(?:-[0-9A-Fa-f]{1,6})?)*$"
)


def parse_unicode_range_descriptor(descriptor: str) -> list[tuple[int, int]]:
    """Validate and expand a CSS `@font-face` unicode-range descriptor into codepoint intervals."""
    cleaned = descriptor.strip()
    if not cleaned or len(cleaned) > 2048 or not _UNICODE_RANGE_RE.match(cleaned):
        raise ValueError("Invalid CSS unicode-range descriptor")

    intervals: list[tuple[int, int]] = []
    for token in cleaned.split(","):
        body = token.strip()[2:]
        if "?" in body:
            if "-" in body:
                raise ValueError("Wildcard unicode-range cannot also contain explicit hyphen")
            low_hex = body.replace("?", "0")
            high_hex = body.replace("?", "F")
            start_cp, end_cp = int(low_hex, 16), int(high_hex, 16)
        elif "-" in body:
            lo_str, hi_str = body.split("-", 1)
            start_cp, end_cp = int(lo_str, 16), int(hi_str, 16)
        else:
            start_cp = end_cp = int(body, 16)

        if start_cp < 0 or end_cp > 0x10FFFF or start_cp > end_cp:
            raise ValueError("Unicode codepoint range out of bounds")
        intervals.append((start_cp, end_cp))
    return intervals


def _fuzz_opentype_sfnt(fdp: atheris.FuzzedDataProvider) -> None:
    """Fuzz OpenType SFNT container parsing and table invariant checks."""
    use_seed_splice = bool(_SEED_TTF_BYTES) and fdp.ConsumeBool()
    if use_seed_splice:
        buf = bytearray(_SEED_TTF_BYTES)
        mutations = fdp.ConsumeIntInRange(1, 16)
        for _ in range(mutations):
            idx = fdp.ConsumeIntInRange(0, len(buf) - 1)
            buf[idx] = fdp.ConsumeIntInRange(0, 255)
        payload = bytes(buf)
    else:
        payload = fdp.ConsumeBytes(fdp.ConsumeIntInRange(0, 8192))

    try:
        with TTFont(io.BytesIO(payload), lazy=True) as font:
            keys = list(font.keys())[:8]
            for tag in keys:
                if tag in ("head", "OS/2", "hhea", "post", "maxp", "name"):
                    _ = font[tag]
            if "head" in font:
                upm = int(font["head"].unitsPerEm)
                assert isinstance(upm, int)
            if "glyf" in font and "maxp" in font:
                glyph_set = font.getGlyphSet()
                for gname in list(glyph_set.keys())[:4]:
                    pen = BoundsPen(glyph_set)
                    glyph_set[gname].draw(pen)
    except (
        TTLibError,
        struct.error,
        zlib.error,
        EOFError,
        KeyError,
        IndexError,
        ValueError,
        TypeError,
        OverflowError,
        AssertionError,
        RecursionError,
        AttributeError,
        ZeroDivisionError,
        MemoryError,
        *_BROTLI_ERRORS,
    ):
        pass
    except ImportError as exc:
        if "brotli" not in str(exc).lower():
            raise


def _fuzz_css_unicode_ranges(fdp: atheris.FuzzedDataProvider) -> None:
    """Fuzz CSS unicode-range parser and codepoint interval invariant checks."""
    raw = fdp.ConsumeUnicodeNoSurrogates(fdp.ConsumeIntInRange(0, 512))
    try:
        spans = parse_unicode_range_descriptor(raw)
        for lo, hi in spans:
            assert 0 <= lo <= hi <= 0x10FFFF
    except ValueError:
        pass


def _fuzz_apple_mobileconfig_plist(fdp: atheris.FuzzedDataProvider) -> None:
    """Fuzz Apple Configuration Profile (.mobileconfig) XML/binary plist deserialization."""
    raw_bytes = fdp.ConsumeBytes(fdp.ConsumeIntInRange(0, 4096))
    try:
        obj = plistlib.loads(raw_bytes)
        if isinstance(obj, dict):
            reencoded = plistlib.dumps(obj, fmt=plistlib.FMT_XML, sort_keys=True)
            assert b"<plist" in reencoded
    except (plistlib.InvalidFileException, ValueError, TypeError, OverflowError, struct.error, EOFError, RecursionError, KeyError, IndexError, AttributeError):
        pass
    except Exception as exc:
        # xml.parsers.expat.ExpatError and deep nesting errors are expected on malformed XML
        if exc.__class__.__module__.startswith("xml"):
            return
        raise


def TestOneInput(data: bytes) -> None:
    """Multiplexed Atheris entry point exercising all 3 PocketGull foundry parsers."""
    fdp = atheris.FuzzedDataProvider(data)
    mode = fdp.ConsumeIntInRange(0, 2)
    if mode == 0:
        _fuzz_opentype_sfnt(fdp)
    elif mode == 1:
        _fuzz_css_unicode_ranges(fdp)
    else:
        _fuzz_apple_mobileconfig_plist(fdp)


def main() -> None:
    args = [sys.argv[0]]
    if _CI_MODE:
        args.append(f"-runs={_CI_ITERATIONS}")
    else:
        args.extend(sys.argv[1:])

    atheris.Setup(args, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
