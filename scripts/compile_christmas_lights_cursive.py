#!/usr/bin/env python3
# SPDX-License-Identifier: OFL-1.1
# Copyright 2026 The PocketGull Project Authors
"""Compile ChristmasLights-Cursive.ttf & .woff2 (OpenType COLRv1 + 4 CPAL Palettes + GSUB calt/ss01)
and update ChristmasLights-Font-Complete.zip.

Features:
  - True single-cord connected lowercase cursive (a-z) with zero-seam overlapped joins
  - OpenType GSUB `calt` high-bridge contextual alternates (a.hi..z.hi after b, o, v, w)
  - OpenType GSUB `ss01` all-lowercase continuous-cord stylistic set
  - Connected cursive majuscule capitals (A-Z) flowing directly into lowercase
  - `[` Bakelite 2-prong wall plug & `]` spun-brass finial rosette (`[gingerbread]`)
  - Accented holiday Latin-1 glyphs (Noël, Season’s Greetings · 2026) with zero tofu
  - 4 CPAL palettes:
      0: Terracotta Hearth (default warm night glow)
      1: Terracotta & Baryta Letterpress Print (0% halo alpha for crisp cardstock printing)
      2: Gingerbread & Royal Icing (#DFD3C1 icing cord + spiced bulbs)
      3: Vintage 1950s Multi-Color C7
"""
from __future__ import annotations

import io
import math
from pathlib import Path
import zipfile

from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables

ROOT = Path(__file__).resolve().parent.parent
CL_DIR = ROOT / "christmas-lights"
FONTS_DIR = CL_DIR / "fonts"
TTF_OUT = FONTS_DIR / "ChristmasLights-Cursive.ttf"
WOFF2_OUT = FONTS_DIR / "ChristmasLights-Cursive.woff2"
ZIP_OUT = FONTS_DIR / "ChristmasLights-Font-Complete.zip"

UPM = 1000
ASCENT = 880
DESCENT = -400
JOIN_LOW_Y = 84
JOIN_HI_Y = 320

# Normalized cursive splines: x in [0, 1], y=0.84 -> Y=0, y=0.74 -> Y=84, y=0.46 -> Y=320
CURSIVE_LOWER: dict[str, dict] = {
    "a": {"w": 560, "hi": False, "main": [[0.0, 0.74], [0.15, 0.48], [0.42, 0.35], [0.64, 0.46], [0.54, 0.80], [0.24, 0.82], [0.20, 0.56], [0.48, 0.36], [0.70, 0.44], [0.74, 0.82], [1.0, 0.74]]},
    "b": {"w": 560, "hi": True,  "main": [[0.0, 0.74], [0.26, 0.38], [0.42, -0.12], [0.22, -0.10], [0.18, 0.46], [0.26, 0.84], [0.62, 0.82], [0.74, 0.56], [0.52, 0.44], [0.76, 0.48], [1.0, 0.46]]},
    "c": {"w": 520, "hi": False, "main": [[0.0, 0.74], [0.20, 0.46], [0.52, 0.35], [0.72, 0.44], [0.52, 0.36], [0.22, 0.54], [0.30, 0.82], [0.66, 0.84], [1.0, 0.74]]},
    "d": {"w": 560, "hi": False, "main": [[0.0, 0.74], [0.16, 0.50], [0.42, 0.36], [0.62, 0.52], [0.48, 0.82], [0.22, 0.78], [0.22, 0.50], [0.52, 0.36], [0.70, 0.16], [0.74, -0.12], [0.72, 0.48], [0.78, 0.83], [1.0, 0.74]]},
    "e": {"w": 520, "hi": False, "main": [[0.0, 0.74], [0.34, 0.62], [0.66, 0.46], [0.50, 0.34], [0.22, 0.48], [0.26, 0.80], [0.62, 0.84], [1.0, 0.74]]},
    "f": {"w": 500, "hi": False, "main": [[0.0, 0.74], [0.32, 0.36], [0.52, -0.12], [0.32, -0.10], [0.30, 0.50], [0.32, 1.22], [0.54, 1.20], [0.52, 0.82], [0.34, 0.68], [0.68, 0.68], [1.0, 0.74]]},
    "g": {"w": 560, "hi": False, "main": [[0.0, 0.74], [0.16, 0.50], [0.44, 0.35], [0.68, 0.48], [0.50, 0.80], [0.22, 0.76], [0.24, 0.48], [0.66, 0.42], [0.70, 0.86], [0.62, 1.24], [0.34, 1.24], [0.34, 0.96], [0.70, 0.80], [1.0, 0.74]]},
    "h": {"w": 560, "hi": False, "main": [[0.0, 0.74], [0.26, 0.36], [0.42, -0.12], [0.22, -0.10], [0.20, 0.46], [0.22, 0.84], [0.30, 0.50], [0.56, 0.38], [0.72, 0.54], [0.76, 0.83], [1.0, 0.74]]},
    "i": {"w": 420, "hi": False, "main": [[0.0, 0.74], [0.34, 0.56], [0.48, 0.36], [0.50, 0.82], [0.74, 0.84], [1.0, 0.74]], "dots": [[0.50, 0.15]]},
    "j": {"w": 440, "hi": False, "main": [[0.0, 0.74], [0.34, 0.56], [0.54, 0.36], [0.56, 0.88], [0.48, 1.24], [0.24, 1.22], [0.26, 0.96], [0.64, 0.80], [1.0, 0.74]], "dots": [[0.55, 0.15]]},
    "k": {"w": 560, "hi": False, "main": [[0.0, 0.74], [0.24, 0.36], [0.40, -0.12], [0.20, -0.10], [0.18, 0.46], [0.20, 0.84], [0.28, 0.58], [0.64, 0.38], [0.58, 0.54], [0.32, 0.60], [0.68, 0.83], [1.0, 0.74]]},
    "l": {"w": 440, "hi": False, "main": [[0.0, 0.74], [0.34, 0.38], [0.54, -0.12], [0.32, -0.10], [0.28, 0.48], [0.42, 0.83], [0.72, 0.84], [1.0, 0.74]]},
    "m": {"w": 760, "hi": False, "main": [[0.0, 0.74], [0.12, 0.40], [0.16, 0.84], [0.22, 0.44], [0.38, 0.38], [0.46, 0.84], [0.52, 0.44], [0.68, 0.38], [0.78, 0.82], [1.0, 0.74]]},
    "n": {"w": 580, "hi": False, "main": [[0.0, 0.74], [0.18, 0.40], [0.22, 0.84], [0.32, 0.46], [0.56, 0.38], [0.72, 0.54], [0.76, 0.83], [1.0, 0.74]]},
    "o": {"w": 540, "hi": True,  "main": [[0.0, 0.74], [0.18, 0.66], [0.46, 0.84], [0.74, 0.62], [0.54, 0.35], [0.22, 0.46], [0.36, 0.54], [0.72, 0.48], [1.0, 0.46]]},
    "p": {"w": 560, "hi": False, "main": [[0.0, 0.74], [0.20, 0.48], [0.24, 1.24], [0.24, 0.50], [0.52, 0.36], [0.74, 0.56], [0.52, 0.82], [0.28, 0.76], [0.68, 0.82], [1.0, 0.74]]},
    "q": {"w": 560, "hi": False, "main": [[0.0, 0.74], [0.16, 0.50], [0.44, 0.35], [0.66, 0.50], [0.46, 0.80], [0.22, 0.74], [0.26, 0.46], [0.66, 0.42], [0.68, 1.24], [0.84, 1.12], [0.74, 0.82], [1.0, 0.74]]},
    "r": {"w": 480, "hi": False, "main": [[0.0, 0.74], [0.22, 0.50], [0.29, 0.32], [0.25, 0.42], [0.60, 0.38], [0.66, 0.82], [1.0, 0.74]]},
    "s": {"w": 520, "hi": False, "main": [[0.0, 0.74], [0.30, 0.50], [0.44, 0.32], [0.68, 0.58], [0.54, 0.84], [0.26, 0.78], [0.66, 0.82], [1.0, 0.74]]},
    "t": {"w": 450, "hi": False, "main": [[0.0, 0.74], [0.34, 0.42], [0.46, -0.04], [0.44, 0.48], [0.52, 0.83], [0.76, 0.84], [1.0, 0.74]], "bars": [[[0.22, 0.25], [0.70, 0.23]]]},
    "u": {"w": 560, "hi": False, "main": [[0.0, 0.74], [0.20, 0.38], [0.24, 0.78], [0.46, 0.84], [0.68, 0.58], [0.70, 0.38], [0.74, 0.82], [1.0, 0.74]]},
    "v": {"w": 540, "hi": True,  "main": [[0.0, 0.74], [0.20, 0.38], [0.46, 0.84], [0.72, 0.42], [0.84, 0.48], [1.0, 0.46]]},
    "w": {"w": 740, "hi": True,  "main": [[0.0, 0.74], [0.14, 0.38], [0.28, 0.84], [0.46, 0.46], [0.64, 0.84], [0.80, 0.42], [0.90, 0.48], [1.0, 0.46]]},
    "x": {"w": 540, "hi": False, "main": [[0.0, 0.74], [0.22, 0.38], [0.68, 0.84], [1.0, 0.74]], "bars": [[[0.66, 0.38], [0.22, 0.84]]]},
    "y": {"w": 560, "hi": False, "main": [[0.0, 0.74], [0.18, 0.38], [0.24, 0.78], [0.48, 0.82], [0.68, 0.40], [0.68, 0.90], [0.58, 1.24], [0.32, 1.22], [0.34, 0.96], [0.70, 0.80], [1.0, 0.74]]},
    "z": {"w": 540, "hi": False, "main": [[0.0, 0.74], [0.26, 0.40], [0.66, 0.40], [0.32, 0.76], [0.64, 0.86], [0.58, 1.24], [0.30, 1.22], [0.34, 0.96], [0.70, 0.80], [1.0, 0.74]]},
}

# Flowing cursive script capitals A-Z (right exit connects seamlessly at y=0.74 -> Y=84 into following lowercase!)
CURSIVE_CAPS: dict[str, dict] = {
    "A": {"w": 660, "strokes": [[[0.10, 0.80], [0.22, 0.84], [0.50, -0.06], [0.74, 0.82], [1.0, 0.74]]], "bars": [[[0.26, 0.50], [0.68, 0.46]]]},
    "B": {"w": 660, "strokes": [[[0.18, -0.04], [0.16, 0.84], [0.14, 0.02], [0.56, -0.06], [0.72, 0.14], [0.52, 0.38], [0.24, 0.40], [0.64, 0.44], [0.78, 0.68], [0.54, 0.85], [0.22, 0.80], [0.74, 0.82], [1.0, 0.74]]]},
    "C": {"w": 620, "strokes": [[[0.78, 0.12], [0.56, -0.06], [0.24, 0.10], [0.14, 0.48], [0.28, 0.82], [0.66, 0.84], [1.0, 0.74]]]},
    "D": {"w": 660, "strokes": [[[0.24, -0.04], [0.20, 0.82], [0.12, 0.74], [0.24, -0.06], [0.62, 0.02], [0.80, 0.40], [0.60, 0.82], [0.26, 0.84], [0.74, 0.82], [1.0, 0.74]]]},
    "E": {"w": 620, "strokes": [[[0.74, 0.04], [0.44, -0.06], [0.22, 0.14], [0.30, 0.38], [0.60, 0.38], [0.28, 0.42], [0.16, 0.66], [0.40, 0.84], [0.72, 0.84], [1.0, 0.74]]]},
    "F": {"w": 600, "strokes": [[[0.78, 0.02], [0.40, -0.06], [0.32, 0.42], [0.22, 0.84], [0.14, 0.76]]], "bars": [[[0.22, 0.40], [0.66, 0.38]]]},
    "G": {"w": 660, "strokes": [[[0.76, 0.10], [0.52, -0.06], [0.22, 0.14], [0.14, 0.52], [0.32, 0.84], [0.68, 0.76], [0.72, 0.46], [0.50, 0.48], [0.74, 0.50], [0.76, 0.82], [1.0, 0.74]]]},
    "H": {"w": 680, "strokes": [[[0.14, 0.04], [0.24, -0.06], [0.20, 0.84]], [[0.72, -0.06], [0.68, 0.50], [0.24, 0.44], [0.70, 0.46], [0.74, 0.82], [1.0, 0.74]]]},
    "I": {"w": 480, "strokes": [[[0.24, 0.06], [0.54, -0.06], [0.46, 0.82], [0.22, 0.80], [0.66, 0.84], [1.0, 0.74]]]},
    "J": {"w": 520, "strokes": [[[0.26, 0.04], [0.62, -0.06], [0.56, 0.84], [0.46, 1.22], [0.20, 1.18], [0.24, 0.92], [0.66, 0.80], [1.0, 0.74]]]},
    "K": {"w": 660, "strokes": [[[0.16, 0.04], [0.24, -0.06], [0.20, 0.84]], [[0.76, -0.04], [0.26, 0.46], [0.62, 0.54], [0.76, 0.82], [1.0, 0.74]]]},
    "L": {"w": 600, "strokes": [[[0.34, -0.06], [0.20, 0.10], [0.28, 0.68], [0.16, 0.84], [0.32, 0.76], [0.68, 0.84], [1.0, 0.74]]]},
    "M": {"w": 800, "strokes": [[[0.08, 0.80], [0.18, 0.84], [0.24, -0.06], [0.48, 0.62], [0.72, -0.06], [0.78, 0.82], [1.0, 0.74]]]},
    "N": {"w": 680, "strokes": [[[0.10, 0.80], [0.20, 0.84], [0.24, -0.06], [0.68, 0.82], [0.74, -0.06], [0.74, 0.78], [1.0, 0.74]]]},
    "O": {"w": 640, "strokes": [[[0.52, -0.06], [0.18, 0.18], [0.16, 0.62], [0.46, 0.84], [0.78, 0.60], [0.74, 0.14], [0.46, -0.02], [0.38, 0.24], [0.76, 0.24]]]},
    "P": {"w": 620, "strokes": [[[0.22, -0.02], [0.20, 0.84], [0.18, 0.02], [0.58, -0.06], [0.78, 0.18], [0.58, 0.46], [0.24, 0.46]]]},
    "Q": {"w": 660, "strokes": [[[0.50, -0.06], [0.18, 0.18], [0.16, 0.62], [0.46, 0.84], [0.76, 0.58], [0.72, 0.12], [0.50, -0.06]], [[0.46, 0.66], [0.76, 0.86], [1.0, 0.74]]]},
    "R": {"w": 660, "strokes": [[[0.20, -0.02], [0.18, 0.84], [0.18, 0.02], [0.58, -0.06], [0.76, 0.18], [0.54, 0.44], [0.24, 0.44], [0.62, 0.56], [0.76, 0.82], [1.0, 0.74]]]},
    "S": {"w": 600, "strokes": [[[0.74, 0.08], [0.48, -0.06], [0.20, 0.12], [0.32, 0.38], [0.72, 0.56], [0.64, 0.84], [0.22, 0.82], [0.16, 0.68], [0.68, 0.84], [1.0, 0.74]]]},
    "T": {"w": 580, "strokes": [[[0.14, 0.06], [0.50, -0.06], [0.84, 0.02]], [[0.50, -0.04], [0.46, 0.82], [0.26, 0.80], [0.68, 0.84], [1.0, 0.74]]]},
    "U": {"w": 660, "strokes": [[[0.14, 0.04], [0.22, -0.04], [0.22, 0.66], [0.46, 0.84], [0.70, 0.58], [0.72, -0.04], [0.74, 0.82], [1.0, 0.74]]]},
    "V": {"w": 620, "strokes": [[[0.14, 0.04], [0.22, -0.04], [0.48, 0.84], [0.76, -0.02], [0.88, 0.14]]]},
    "W": {"w": 780, "strokes": [[[0.10, 0.04], [0.18, -0.04], [0.30, 0.84], [0.48, 0.24], [0.66, 0.84], [0.82, -0.02], [0.92, 0.14]]]},
    "X": {"w": 620, "strokes": [[[0.16, 0.02], [0.74, 0.82], [1.0, 0.74]], [[0.76, -0.02], [0.18, 0.84]]]},
    "Y": {"w": 620, "strokes": [[[0.16, 0.02], [0.24, 0.46], [0.48, 0.52], [0.70, -0.02], [0.66, 0.88], [0.54, 1.22], [0.28, 1.18], [0.32, 0.94], [0.70, 0.80], [1.0, 0.74]]]},
    "Z": {"w": 600, "strokes": [[[0.18, 0.04], [0.74, -0.02], [0.24, 0.82], [0.72, 0.84], [1.0, 0.74]]], "bars": [[[0.30, 0.42], [0.66, 0.40]]]},
}

SYMBOLS_AND_DIGITS: dict[str, dict] = {
    "0": {"name": "zero",  "w": 560, "strokes": [[[0.50, 0.02], [0.20, 0.22], [0.18, 0.66], [0.50, 0.84], [0.80, 0.64], [0.78, 0.20], [0.50, 0.02]]]},
    "1": {"name": "one",   "w": 440, "strokes": [[[0.26, 0.20], [0.52, 0.02], [0.50, 0.84]], [[0.26, 0.84], [0.76, 0.84]]]},
    "2": {"name": "two",   "w": 540, "strokes": [[[0.20, 0.20], [0.44, 0.02], [0.74, 0.12], [0.72, 0.38], [0.20, 0.84], [0.82, 0.84]]]},
    "3": {"name": "three", "w": 540, "strokes": [[[0.22, 0.14], [0.50, 0.02], [0.76, 0.18], [0.52, 0.42], [0.38, 0.42], [0.78, 0.58], [0.64, 0.84], [0.22, 0.78]]]},
    "4": {"name": "four",  "w": 560, "strokes": [[[0.66, 0.84], [0.68, 0.02], [0.16, 0.60], [0.84, 0.60]]]},
    "5": {"name": "five",  "w": 540, "strokes": [[[0.76, 0.04], [0.26, 0.04], [0.22, 0.42], [0.66, 0.40], [0.80, 0.62], [0.60, 0.84], [0.20, 0.78]]]},
    "6": {"name": "six",   "w": 540, "strokes": [[[0.74, 0.10], [0.46, 0.02], [0.20, 0.34], [0.22, 0.74], [0.54, 0.84], [0.78, 0.64], [0.56, 0.44], [0.22, 0.50]]]},
    "7": {"name": "seven", "w": 520, "strokes": [[[0.18, 0.04], [0.82, 0.04], [0.38, 0.84]]]},
    "8": {"name": "eight", "w": 560, "strokes": [[[0.50, 0.42], [0.24, 0.24], [0.34, 0.02], [0.68, 0.04], [0.76, 0.26], [0.50, 0.42], [0.20, 0.62], [0.32, 0.84], [0.70, 0.82], [0.80, 0.60], [0.50, 0.42]]]},
    "9": {"name": "nine",  "w": 540, "strokes": [[[0.76, 0.38], [0.44, 0.46], [0.20, 0.28], [0.38, 0.02], [0.72, 0.12], [0.76, 0.56], [0.54, 0.84], [0.24, 0.80]]]},
    "&": {"name": "ampersand", "w": 640, "connect": True, "strokes": [[[0.0, 0.74], [0.74, 0.84], [0.24, 0.32], [0.42, 0.06], [0.64, 0.18], [0.52, 0.44], [0.18, 0.70], [0.40, 0.85], [0.76, 0.62], [1.0, 0.74]]]},
    "!": {"name": "exclam", "w": 320, "strokes": [[[0.50, 0.02], [0.48, 0.58]]], "dots": [[0.48, 0.82]]},
    "?": {"name": "question", "w": 500, "strokes": [[[0.22, 0.20], [0.46, 0.02], [0.76, 0.16], [0.72, 0.38], [0.48, 0.54], [0.48, 0.64]]], "dots": [[0.48, 0.82]]},
    ".": {"name": "period", "w": 260, "strokes": [], "dots": [[0.50, 0.82]]},
    ",": {"name": "comma", "w": 280, "strokes": [[[0.54, 0.78], [0.48, 0.92], [0.36, 1.02]]]},
    ":": {"name": "colon", "w": 280, "strokes": [], "dots": [[0.50, 0.44], [0.50, 0.82]]},
    "-": {"name": "hyphen", "w": 400, "strokes": [[[0.18, 0.50], [0.82, 0.50]]]},
    "\u2013": {"name": "endash", "w": 500, "strokes": [[[0.14, 0.50], [0.86, 0.50]]]},
    "\u2014": {"name": "emdash", "w": 680, "strokes": [[[0.10, 0.50], [0.90, 0.50]]]},
    "\u00b7": {"name": "periodcentered", "w": 300, "strokes": [], "dots": [[0.50, 0.48]]},
    "'": {"name": "quotesingle", "w": 240, "strokes": [[[0.54, 0.04], [0.46, 0.24]]]},
    "\u2019": {"name": "quoteright", "w": 260, "strokes": [[[0.56, 0.04], [0.52, 0.18], [0.40, 0.28]]]},
    '"': {"name": "quotedbl", "w": 360, "strokes": [[[0.36, 0.04], [0.30, 0.24]], [[0.68, 0.04], [0.62, 0.24]]]},
    "(": {"name": "parenleft", "w": 340, "strokes": [[[0.66, -0.04], [0.34, 0.44], [0.62, 0.96]]]},
    ")": {"name": "parenright", "w": 340, "strokes": [[[0.34, -0.04], [0.66, 0.44], [0.38, 0.96]]]},
    "+": {"name": "plus", "w": 480, "strokes": [[[0.20, 0.48], [0.80, 0.48]], [[0.50, 0.22], [0.50, 0.74]]]},
    "/": {"name": "slash", "w": 420, "strokes": [[[0.78, -0.02], [0.22, 0.92]]]},
}

# Accented holiday Latin-1 letters (e.g. Joyeux Noël, Feliz Navidad, Café)
ACCENTED_LOWER: list[tuple[int, str, str, str]] = [
    (0x00E9, "eacute", "e", "acute"),
    (0x00E8, "egrave", "e", "grave"),
    (0x00EA, "ecircumflex", "e", "circum"),
    (0x00EB, "edieresis", "e", "dieresis"),
    (0x00E1, "aacute", "a", "acute"),
    (0x00E4, "adieresis", "a", "dieresis"),
    (0x00ED, "iacute", "i", "acute"),
    (0x00EF, "idieresis", "i", "dieresis"),
    (0x00F1, "ntilde", "n", "tilde"),
    (0x00F3, "oacute", "o", "acute"),
    (0x00F6, "odieresis", "o", "dieresis"),
    (0x00FA, "uacute", "u", "acute"),
    (0x00FC, "udieresis", "u", "dieresis"),
]


def to_ot_y(norm_y: float) -> float:
    return (0.84 - norm_y) * 840.0


def catmull_rom(pts: list[tuple[float, float]], steps: int = 7) -> list[tuple[float, float]]:
    if len(pts) < 2:
        return list(pts)
    if len(pts) == 2:
        return list(pts)
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out: list[tuple[float, float]] = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for s in range(steps):
            t = s / float(steps)
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(pts[-1])
    return out


def resample_poly(pts: list[tuple[float, float]], step: float = 24.0) -> list[tuple[float, float]]:
    if len(pts) < 2:
        return list(pts)
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        dist = math.hypot(b[0] - a[0], b[1] - a[1])
        if dist < 1e-3:
            continue
        cnt = max(1, int(round(dist / step)))
        for k in range(1, cnt + 1):
            t = k / float(cnt)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def add_cw_polygon(pen: TTGlyphPen, poly: list[tuple[float, float]]) -> None:
    """Emit a clockwise TrueType contour (positive ink fill in TrueType convention)."""
    if len(poly) < 3:
        return
    # Signed shoelace area in Y-up coordinates: negative = clockwise, positive = counter-clockwise
    area2 = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        area2 += (x1 * y2 - x2 * y1)
    pts = list(reversed(poly)) if area2 > 0 else list(poly)
    ipts = [(int(round(x)), int(round(y))) for x, y in pts]
    dedup = [ipts[0]]
    for pt in ipts[1:]:
        if pt != dedup[-1]:
            dedup.append(pt)
    if len(dedup) > 1 and dedup[-1] == dedup[0]:
        dedup.pop()
    if len(dedup) < 3:
        return
    pen.moveTo(dedup[0])
    for pt in dedup[1:]:
        pen.lineTo(pt)
    pen.closePath()


def stroke_polyline_polygon(pts: list[tuple[float, float]], half_w: float = 13.0) -> list[tuple[float, float]]:
    """Expand an open polyline into a smooth round-capped closed tube contour."""
    clean = [pts[0]]
    for p in pts[1:]:
        if math.hypot(p[0] - clean[-1][0], p[1] - clean[-1][1]) >= 2.5:
            clean.append(p)
    if len(clean) < 2:
        cx, cy = clean[0]
        return [(cx + half_w * math.cos(a), cy + half_w * math.sin(a)) for a in [k * math.pi / 6 for k in range(12)]]

    left_side: list[tuple[float, float]] = []
    right_side: list[tuple[float, float]] = []
    n = len(clean)
    for i, (x, y) in enumerate(clean):
        if i == 0:
            dx, dy = clean[1][0] - x, clean[1][1] - y
        elif i == n - 1:
            dx, dy = x - clean[i - 1][0], y - clean[i - 1][1]
        else:
            dx, dy = clean[i + 1][0] - clean[i - 1][0], clean[i + 1][1] - clean[i - 1][1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        left_side.append((x + nx * half_w, y + ny * half_w))
        right_side.append((x - nx * half_w, y - ny * half_w))

    # Semicircular end caps (5 intermediate points each)
    end_x, end_y = clean[-1]
    end_ang = math.atan2(clean[-1][1] - clean[-2][1], clean[-1][0] - clean[-2][0])
    end_cap = [
        (end_x + half_w * math.cos(end_ang + math.pi * 0.5 - (k / 6.0) * math.pi),
         end_y + half_w * math.sin(end_ang + math.pi * 0.5 - (k / 6.0) * math.pi))
        for k in range(1, 6)
    ]

    st_x, st_y = clean[0]
    st_ang = math.atan2(clean[1][1] - st_y, clean[1][0] - st_x)
    start_cap = [
        (st_x + half_w * math.cos(st_ang - math.pi * 0.5 - (k / 6.0) * math.pi),
         st_y + half_w * math.sin(st_ang - math.pi * 0.5 - (k / 6.0) * math.pi))
        for k in range(1, 6)
    ]
    return left_side + end_cap + list(reversed(right_side)) + start_cap


def ellipse_poly(cx: float, cy: float, rx: float, ry: float, rot: float, sides: int = 12) -> list[tuple[float, float]]:
    cr, sr = math.cos(rot), math.sin(rot)
    out = []
    for k in range(sides):
        a = (k / float(sides)) * math.pi * 2.0
        ux, uy = rx * math.cos(a), ry * math.sin(a)
        out.append((cx + ux * cr - uy * sr, cy + ux * sr + uy * cr))
    return out


def rect_poly(cx: float, cy: float, hw: float, hh: float, rot: float) -> list[tuple[float, float]]:
    cr, sr = math.cos(rot), math.sin(rot)
    corners = [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]
    return [(cx + ux * cr - uy * sr, cy + ux * sr + uy * cr) for ux, uy in corners]


def empty_glyph():
    pen = TTGlyphPen(None)
    return pen.glyph()


def glyph_lsb(g) -> int:
    if getattr(g, "numberOfContours", 0) > 0 and getattr(g, "coordinates", None):
        return int(min(pt[0] for pt in g.coordinates))
    return 0


def register_glyph(glyphs_dict: dict, hmtx_dict: dict, name: str, g, width: int) -> None:
    glyphs_dict[name] = g
    hmtx_dict[name] = (width, glyph_lsb(g))


def build_bulb_glyph_layers(
    glyphs_dict: dict,
    hmtx_dict: dict,
    colr_map: dict,
    gname: str,
    width: int,
    polylines_ot: list[list[tuple[float, float]]],
    floating_bulbs_ot: list[tuple[float, float, float]],
    seed: int,
    extra_cord_polys: list[list[tuple[float, float]]] | None = None,
    extra_brass_polys: list[list[tuple[float, float]]] | None = None,
    place_cord_bulbs: bool = True,
) -> None:
    """Create base monochrome glyph + 13 COLRv1 component layer glyphs for one character."""
    cord_pen = TTGlyphPen(None)
    base_pen = TTGlyphPen(None)
    halo_pens = [TTGlyphPen(None) for _ in range(5)]
    bulb_pens = [TTGlyphPen(None) for _ in range(5)]
    sock_pen = TTGlyphPen(None)
    fil_pen = TTGlyphPen(None)

    has_cord = False
    has_halo = [False] * 5
    has_bulb = [False] * 5
    has_sock = False
    has_fil = False

    for poly_line in polylines_ot:
        dense = resample_poly(poly_line, 34.0)
        tube = stroke_polyline_polygon(dense, half_w=13.0)
        add_cw_polygon(cord_pen, tube)
        add_cw_polygon(base_pen, tube)
        has_cord = True

    if extra_cord_polys:
        for ep in extra_cord_polys:
            add_cw_polygon(cord_pen, ep)
            add_cw_polygon(base_pen, ep)
            has_cord = True

    if extra_brass_polys:
        for bp in extra_brass_polys:
            add_cw_polygon(sock_pen, bp)
            add_cw_polygon(base_pen, bp)
            has_sock = True

    # Place C7 glass bulbs every ~136 UPM along each cord polyline
    bulb_sites: list[tuple[float, float, float]] = []
    if place_cord_bulbs:
        for p_idx, poly_line in enumerate(polylines_ot):
            spaced = resample_poly(poly_line, 136.0)
            for i, (bx, by) in enumerate(spaced):
                # Keep bulbs slightly inset from exact x=0/x=width ligature weld seam so neighbors never collide
                if len(spaced) > 2 and (bx < 42 or bx > width - 42):
                    continue
                prv = spaced[max(0, i - 1)]
                nxt = spaced[min(len(spaced) - 1, i + 1)]
                tang = math.atan2(nxt[1] - prv[1], nxt[0] - prv[0])
                # Alternate outward normal side slightly for natural 1950s alternating bulb hang
                side = 1.0 if ((i + p_idx + seed) % 2 == 0) else -1.0
                norm_ang = tang + side * (math.pi * 0.5)
                bulb_sites.append((bx, by, norm_ang))

    for fbx, fby, fang in floating_bulbs_ot:
        bulb_sites.append((fbx, fby, fang))

    for b_idx, (bx, by, norm_ang) in enumerate(bulb_sites):
        c_slot = (seed + b_idx) % 5
        ux, uy = math.cos(norm_ang), math.sin(norm_ang)
        rot = norm_ang - math.pi * 0.5

        # Brass screw socket seated on the wire
        sx, sy = bx + ux * 10.0, by + uy * 10.0
        s_poly = rect_poly(sx, sy, hw=11.5, hh=8.0, rot=rot)
        add_cw_polygon(sock_pen, s_poly)
        has_sock = True

        # C7 teardrop/elliptical glass bulb + soft outer glow halo + inner filament
        gx, gy = bx + ux * 34.0, by + uy * 34.0
        h_poly = ellipse_poly(gx, gy, rx=44.0, ry=50.0, rot=rot, sides=8)
        b_poly = ellipse_poly(gx, gy, rx=18.5, ry=26.5, rot=rot, sides=10)
        f_poly = ellipse_poly(bx + ux * 31.0, by + uy * 31.0, rx=6.5, ry=11.0, rot=rot, sides=6)

        add_cw_polygon(halo_pens[c_slot], h_poly)
        add_cw_polygon(bulb_pens[c_slot], b_poly)
        add_cw_polygon(base_pen, b_poly)
        add_cw_polygon(fil_pen, f_poly)
        has_halo[c_slot] = True
        has_bulb[c_slot] = True
        has_fil = True

    base_g = base_pen.glyph() if (has_cord or any(has_bulb) or has_sock) else empty_glyph()
    register_glyph(glyphs_dict, hmtx_dict, gname, base_g, width)

    layers = []
    if has_cord:
        cname = f"cord_{gname}"
        register_glyph(glyphs_dict, hmtx_dict, cname, cord_pen.glyph(), width)
        layers.append({"Format": otTables.PaintFormat.PaintGlyph, "Glyph": cname, "Paint": {"Format": otTables.PaintFormat.PaintSolid, "PaletteIndex": 0, "Alpha": 1.0}})

    for c_slot in range(5):
        if has_halo[c_slot]:
            hname = f"h{c_slot}_{gname}"
            register_glyph(glyphs_dict, hmtx_dict, hname, halo_pens[c_slot].glyph(), width)
            layers.append({"Format": otTables.PaintFormat.PaintGlyph, "Glyph": hname, "Paint": {"Format": otTables.PaintFormat.PaintSolid, "PaletteIndex": 8 + c_slot, "Alpha": 1.0}})
        if has_bulb[c_slot]:
            bname = f"b{c_slot}_{gname}"
            register_glyph(glyphs_dict, hmtx_dict, bname, bulb_pens[c_slot].glyph(), width)
            layers.append({"Format": otTables.PaintFormat.PaintGlyph, "Glyph": bname, "Paint": {"Format": otTables.PaintFormat.PaintSolid, "PaletteIndex": 2 + c_slot, "Alpha": 1.0}})

    if has_sock:
        sname = f"sock_{gname}"
        register_glyph(glyphs_dict, hmtx_dict, sname, sock_pen.glyph(), width)
        layers.append({"Format": otTables.PaintFormat.PaintGlyph, "Glyph": sname, "Paint": {"Format": otTables.PaintFormat.PaintSolid, "PaletteIndex": 1, "Alpha": 1.0}})

    if has_fil:
        fname = f"fil_{gname}"
        register_glyph(glyphs_dict, hmtx_dict, fname, fil_pen.glyph(), width)
        layers.append({"Format": otTables.PaintFormat.PaintSolid if False else otTables.PaintFormat.PaintGlyph, "Glyph": fname, "Paint": {"Format": otTables.PaintFormat.PaintSolid, "PaletteIndex": 7, "Alpha": 1.0}})

    if layers:
        colr_map[gname] = {"Format": otTables.PaintFormat.PaintColrLayers, "Layers": layers}


def convert_cursive_letter(spec: dict, high_entry: bool) -> tuple[int, list[list[tuple[float, float]]], list[tuple[float, float, float]]]:
    w = int(spec["w"])
    raw = [[p[0], p[1]] for p in spec["main"]]
    if high_entry:
        raw[0][1] = 0.46
    ot_ctrl = []
    for i, (px, py) in enumerate(raw):
        ox = px * w
        oy = to_ot_y(py)
        if i == 0:
            ox = -6.0
            oy = float(JOIN_HI_Y if high_entry else JOIN_LOW_Y)
        elif i == len(raw) - 1:
            ox = float(w + 6.0)
            oy = float(JOIN_HI_Y if spec["hi"] else JOIN_LOW_Y)
        ot_ctrl.append((ox, oy))

    polys = [catmull_rom(ot_ctrl, steps=7)]
    for bar in spec.get("bars", []):
        b_pts = [(bp[0] * w, to_ot_y(bp[1])) for bp in bar]
        polys.append(b_pts)
    floats = [(dp[0] * w, to_ot_y(dp[1]), math.pi * 0.5) for dp in spec.get("dots", [])]
    return w, polys, floats


def diacritic_extras(w: int, kind: str) -> tuple[list[list[tuple[float, float]]], list[tuple[float, float, float]]]:
    cx = w * 0.50
    if kind == "dieresis":
        return [], [(cx - 58.0, 520.0, math.pi * 0.5), (cx + 58.0, 520.0, math.pi * 0.5)]
    if kind == "acute":
        return [[(cx - 26.0, 500.0), (cx + 46.0, 590.0)]], [(cx + 12.0, 548.0, math.pi * 0.65)]
    if kind == "grave":
        return [[(cx - 46.0, 590.0), (cx + 26.0, 500.0)]], [(cx - 12.0, 548.0, math.pi * 0.35)]
    if kind == "circum":
        return [[(cx - 58.0, 505.0), (cx, 595.0), (cx + 58.0, 505.0)]], [(cx, 585.0, math.pi * 0.5)]
    if kind == "tilde":
        return [catmull_rom([(cx - 72.0, 525.0), (cx - 24.0, 575.0), (cx + 24.0, 515.0), (cx + 72.0, 565.0)], 5)], []
    return [], []


def hex_rgba(h: str) -> tuple[float, float, float, float]:
    h = h.lstrip("#")
    r, g, b, a = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16)
    return (r / 255.0, g / 255.0, b / 255.0, a / 255.0)


def compile_font() -> dict:
    glyphs: dict[str, object] = {}
    hmtx: dict[str, tuple[int, int]] = {}
    cmap: dict[int, str] = {}
    colr_map: dict[str, dict] = {}

    # 1. .notdef & space
    notdef_pen = TTGlyphPen(None)
    add_cw_polygon(notdef_pen, [(60, 0), (60, 700), (440, 700), (440, 0)])
    glyphs[".notdef"] = notdef_pen.glyph()
    hmtx[".notdef"] = (500, 60)

    glyphs["space"] = empty_glyph()
    hmtx["space"] = (280, 0)
    cmap[0x20] = "space"
    cmap[0xA0] = "space"

    # 2. Lowercase connected single-cord cursive a..z + high-bridge alternates a.hi..z.hi
    for idx, ch in enumerate("abcdefghijklmnopqrstuvwxyz"):
        spec = CURSIVE_LOWER[ch]
        w, polys, floats = convert_cursive_letter(spec, high_entry=False)
        build_bulb_glyph_layers(glyphs, hmtx, colr_map, ch, w, polys, floats, seed=idx + 1)
        cmap[ord(ch)] = ch

        g_hi = f"{ch}.hi"
        w_hi, polys_hi, floats_hi = convert_cursive_letter(spec, high_entry=True)
        build_bulb_glyph_layers(glyphs, hmtx, colr_map, g_hi, w_hi, polys_hi, floats_hi, seed=idx + 29)

    # 3. Cursive Majuscule Capitals A..Z (whose right baseline tail connects seamlessly into following a..z)
    for idx, ch in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
        spec = CURSIVE_CAPS[ch]
        w = int(spec["w"])
        polys = []
        for s_pts in spec["strokes"]:
            ot_ctrl = []
            for p_i, (px, py) in enumerate(s_pts):
                ox = px * w
                oy = to_ot_y(py)
                if p_i == len(s_pts) - 1 and abs(px - 1.0) < 1e-3 and abs(py - 0.74) < 1e-3:
                    ox = float(w + 6.0)
                    oy = float(JOIN_LOW_Y)
                ot_ctrl.append((ox, oy))
            polys.append(catmull_rom(ot_ctrl, steps=7))
        for bar in spec.get("bars", []):
            polys.append([(bp[0] * w, to_ot_y(bp[1])) for bp in bar])
        build_bulb_glyph_layers(glyphs, hmtx, colr_map, ch, w, polys, [], seed=60 + idx)
        cmap[ord(ch)] = ch

    # 4. Digits & Punctuation
    for idx, (ch, spec) in enumerate(SYMBOLS_AND_DIGITS.items()):
        gname = spec["name"]
        w = int(spec["w"])
        polys = []
        for s_pts in spec["strokes"]:
            ot_ctrl = []
            for p_i, (px, py) in enumerate(s_pts):
                ox = px * w
                oy = to_ot_y(py)
                if spec.get("connect"):
                    if p_i == 0:
                        ox, oy = -6.0, float(JOIN_LOW_Y)
                    elif p_i == len(s_pts) - 1:
                        ox, oy = float(w + 6.0), float(JOIN_LOW_Y)
                ot_ctrl.append((ox, oy))
            polys.append(catmull_rom(ot_ctrl, steps=6))
        floats = [(dp[0] * w, to_ot_y(dp[1]), math.pi * 0.5) for dp in spec.get("dots", [])]
        build_bulb_glyph_layers(glyphs, hmtx, colr_map, gname, w, polys, floats, seed=100 + idx)
        cmap[ord(ch)] = gname

    # 5. `[` Bakelite 2-Prong Wall Plug (connects out at Y=84) & `]` Spun-Brass Finial Rosette (connects in at Y=84 & Y=320)
    plug_w = 430
    plug_lead = [catmull_rom([(232.0, 210.0), (318.0, 92.0), (float(plug_w + 6), float(JOIN_LOW_Y))], 6)]
    plug_body = [rect_poly(168.0, 210.0, hw=66.0, hh=78.0, rot=0.0)]
    plug_prongs = [
        rect_poly(62.0, 246.0, hw=40.0, hh=13.0, rot=0.0),
        rect_poly(62.0, 174.0, hw=40.0, hh=13.0, rot=0.0),
    ]
    build_bulb_glyph_layers(
        glyphs, hmtx, colr_map, "bracketleft", plug_w, plug_lead, [], seed=141,
        extra_cord_polys=plug_body, extra_brass_polys=plug_prongs, place_cord_bulbs=False,
    )
    cmap[ord("[")] = "bracketleft"

    fin_w = 340
    for g_fin, in_y in (("bracketright", JOIN_LOW_Y), ("bracketright.hi", JOIN_HI_Y)):
        fin_lead = [catmull_rom([(-6.0, float(in_y)), (118.0, 72.0), (242.0, 210.0)], 6)]
        fin_ring = [ellipse_poly(252.0, 210.0, rx=46.0, ry=46.0, rot=0.0, sides=16)]
        fin_pin = [ellipse_poly(252.0, 210.0, rx=18.0, ry=18.0, rot=0.0, sides=12)]
        build_bulb_glyph_layers(
            glyphs, hmtx, colr_map, g_fin, fin_w, fin_lead, [], seed=145,
            extra_cord_polys=fin_pin, extra_brass_polys=fin_ring, place_cord_bulbs=False,
        )
    cmap[ord("]")] = "bracketright"

    # 6. Accented holiday Latin-1 lowercase + .hi alternates (e.g. Noël, Café)
    for idx, (cp, gname, base_ch, dia_kind) in enumerate(ACCENTED_LOWER):
        spec = dict(CURSIVE_LOWER[base_ch])
        if base_ch == "i":
            spec["dots"] = []
        for is_hi, suf in ((False, ""), (True, ".hi")):
            w, polys, floats = convert_cursive_letter(spec, high_entry=is_hi)
            d_polys, d_floats = diacritic_extras(w, dia_kind)
            build_bulb_glyph_layers(
                glyphs, hmtx, colr_map, gname + suf, w,
                polys + d_polys, floats + d_floats, seed=160 + idx * 2 + int(is_hi),
            )
        cmap[cp] = gname
        # Map uppercase accented codepoint (e.g. Ë U+00CB -> edieresis) for zero-tofu safety
        up_cp = ord(chr(cp).upper())
        if up_cp not in cmap:
            cmap[up_cp] = gname

    glyph_order = [".notdef", "space"] + [g for g in glyphs if g not in (".notdef", "space")]

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(hmtx)
    fb.setupHorizontalHeader(ascent=ASCENT, descent=DESCENT, lineGap=0)
    fb.setupNameTable({
        "copyright": "Copyright 2026 The PocketGull Project Authors",
        "familyName": "Christmas Lights Cursive",
        "styleName": "Regular",
        "uniqueFontIdentifier": "4.100;PGUL;ChristmasLightsCursive-Regular",
        "fullName": "Christmas Lights Cursive Regular",
        "version": "Version 4.100; The PocketGull Project Authors; OFL 1.1",
        "psName": "ChristmasLightsCursive-Regular",
        "manufacturer": "PocketGull Typefoundry",
        "designer": "The PocketGull Project Authors",
        "description": "Single-cord connected cursive COLRv1 holiday font with contextual high-bridge joins (calt), Bakelite plug [words], and 4 CPAL palettes.",
        "licenseDescription": "SIL Open Font License 1.1",
        "licenseInfoURL": "https://openfontlicense.org",
    })
    fb.setupOS2(
        sTypoAscender=ASCENT,
        sTypoDescender=DESCENT,
        sTypoLineGap=0,
        usWinAscent=920,
        usWinDescent=420,
        sxHeight=420,
        sCapHeight=740,
        achVendID="PGUL",
        fsType=0,
    )
    fb.setupPost(isFixedPitch=0)
    fb.font["head"].fontRevision = 4.1

    # 4 Built-In CPAL Palettes (13 entries each: 0=cord, 1=brass, 2..6=bulbs, 7=filament, 8..12=halos)
    palettes_hex = [
        # Palette 0: Terracotta Hearth (default warm dark-mode comfort)
        ["#264B37FF", "#9C7B4FFF", "#D9825BFF", "#C96844FF", "#E2B574FF", "#6FA07AFF", "#EFE3CEFF", "#FBF3E4FF",
         "#D9825B33", "#C9684433", "#E2B57433", "#6FA07A33", "#EFE3CE33"],
        # Palette 1: Terracotta & Baryta Letterpress Print (0% halo alpha for crisp cardstock printing)
        ["#1B4332FF", "#856535FF", "#B63E2EFF", "#C96844FF", "#286646FF", "#356282FF", "#C48A2CFF", "#FFFDF6FF",
         "#B63E2E00", "#C9684400", "#28664600", "#35628200", "#C48A2C00"],
        # Palette 2: Gingerbread & Royal Icing (#DFD3C1 royal-icing cord)
        ["#DFD3C1FF", "#A8844CFF", "#CF724EFF", "#D6AD5CFF", "#6FA07AFF", "#EFE4D2FF", "#C85A48FF", "#FFFDF5FF",
         "#CF724E3B", "#D6AD5C3B", "#6FA07A3B", "#EFE4D23B", "#C85A483B"],
        # Palette 3: Vintage 1950s Multi-Color C7
        ["#225A35FF", "#9C7C48FF", "#FFB347FF", "#FF5C66FF", "#3FB950FF", "#58A6FFFF", "#FFF1CFFF", "#FFFDF5FF",
         "#FFB3473D", "#FF5C663D", "#3FB9503D", "#58A6FF3D", "#FFF1CF3D"],
    ]
    fb.font["CPAL"] = buildCPAL([[hex_rgba(c) for c in pal] for pal in palettes_hex])
    fb.font["COLR"] = buildCOLR(colr_map, version=1)

    # OpenType GSUB: ss01 (All-Lowercase Continuous Cord) -> calt (High-Bridge Contextual Joins after b, o, v, w)
    acc_names = [gn for _, gn, _, _ in ACCENTED_LOWER]
    low_targets = list("abcdefghijklmnopqrstuvwxyz") + acc_names + ["bracketright"]
    hi_repls = [f"{g}.hi" for g in low_targets]
    high_exits = ["b", "o", "v", "w", "b.hi", "o.hi", "v.hi", "w.hi", "oacute", "odieresis", "oacute.hi", "odieresis.hi"]

    fea_code = f"""
    languagesystem DFLT dflt;
    languagesystem latn dflt;

    @CAPS = [{' '.join('ABCDEFGHIJKLMNOPQRSTUVWXYZ')}];
    @LOWS = [{' '.join('abcdefghijklmnopqrstuvwxyz')}];
    @HIGH_EXIT = [{' '.join(high_exits)}];
    @LOW_ENTRY = [{' '.join(low_targets)}];
    @HIGH_ENTRY = [{' '.join(hi_repls)}];

    feature ss01 {{
        sub @CAPS by @LOWS;
    }} ss01;

    feature calt {{
        sub @HIGH_EXIT @LOW_ENTRY' by @HIGH_ENTRY;
    }} calt;
    """
    addOpenTypeFeaturesFromString(fb.font, fea_code)

    # Save 2-byte word-aligned TTF & Brotli WOFF2
    FONTS_DIR.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    fb.font.save(buf)
    raw_ttf = buf.getvalue()
    if len(raw_ttf) % 2 == 1:
        raw_ttf += b"\x00"
    TTF_OUT.write_bytes(raw_ttf)

    w2_font = TTFont(io.BytesIO(raw_ttf))
    w2_font.flavor = "woff2"
    w2_font.save(str(WOFF2_OUT))

    # Update ChristmasLights-Font-Complete.zip cleanly (preserving existing 10 fonts + poster + adding Cursive TTF/WOFF2)
    update_complete_zip()

    return {
        "status": "OK",
        "glyphCount": len(glyph_order),
        "cmapCount": len(cmap),
        "colrBaseGlyphs": len(colr_map),
        "cpalPalettes": len(palettes_hex),
        "ttfBytes": TTF_OUT.stat().st_size,
        "woff2Bytes": WOFF2_OUT.stat().st_size,
        "zipBytes": ZIP_OUT.stat().st_size,
    }


def update_complete_zip() -> None:
    readme = """Christmas Lights Font x PocketGull Lumen - Holiday Double-Feature 2026
PocketGull Typefoundry (PocketGull LLC)
Live Specimen & Card Studio: https://font.pocketgull.app/christmas-lights/
Artisan Foundry Storefront: https://font.pocketgull.app/artisan_foundry.html

========================================================================
INCLUDED STYLES (12 FONT FILES + STUDIO POSTER)
========================================================================
1. ChristmasLights-Cursive.ttf / .woff2   (NEW! Single-Cord Connected Cursive COLRv1)
   - Contextual high-bridge joins (`calt`) after b, o, v, w
   - Stylistic Set `ss01`: converts ALL-CAPS input into continuous lowercase cord
   - Type [gingerbread] or [merry] for 2-prong Bakelite wall plug & brass finial!
   - 4 CPAL Palettes: 0=Terracotta Hearth, 1=Baryta Print, 2=Gingerbread & Icing, 3=Vintage Multi
2. ChristmasLights-Color.ttf / .woff2     (Block Capitals COLRv1 + 3 CPAL palettes)
3. ChristmasLights-VF.ttf / .woff2        (Variable Font, TNGL axis 0..100)
4. ChristmasLights-Untangled.ttf / .woff2 (Static crisp monoline letterforms)
5. ChristmasLights-Tangled.ttf / .woff2   (Static coiled cord letterforms)
6. PocketGull-Lumen-COLR.ttf / .woff2     (COLR v0, 9 CPAL palettes, ss01..ss16)
7. ChristmasLightsFont-Specimen.jpg       (1376x768 Studio Broadside Poster)

========================================================================
QUICK CSS USAGE
========================================================================
@font-palette-values --cl-cursive-gingerbread {
  font-family: "Christmas Lights Cursive";
  base-palette: 2;
}

.card-cursive {
  font-family: "Christmas Lights Cursive", cursive;
  font-palette: --cl-cursive-gingerbread;
}

========================================================================
LICENSING
========================================================================
- Open Holiday Bundle: Free for personal and open projects under SIL OFL 1.1.
- Commercial Studio Patron Pass ($49 one-time):
  Checkout: https://buy.stripe.com/cNibJ21eqcw5dntguL33W02
- Unlimited Agency License ($199 one-time):
  Checkout: https://buy.stripe.com/7sY3cw3my53Ddnt4M333W03
"""
    font_files = [
        "ChristmasLights-Cursive.ttf",
        "ChristmasLights-Cursive.woff2",
        "ChristmasLights-Color.ttf",
        "ChristmasLights-Color.woff2",
        "ChristmasLights-VF.ttf",
        "ChristmasLights-VF.woff2",
        "ChristmasLights-Untangled.ttf",
        "ChristmasLights-Untangled.woff2",
        "ChristmasLights-Tangled.ttf",
        "ChristmasLights-Tangled.woff2",
        "PocketGull-Lumen-COLR.ttf",
        "PocketGull-Lumen-COLR.woff2",
    ]
    tmp_zip = ZIP_OUT.with_suffix(".tmp.zip")
    with zipfile.ZipFile(tmp_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for fn in font_files:
            fpath = FONTS_DIR / fn
            if fpath.is_file():
                zf.write(fpath, f"ChristmasLights-Font/fonts/{fn}")
        poster = CL_DIR / "specimen.jpg"
        if poster.is_file():
            zf.write(poster, "ChristmasLights-Font/ChristmasLightsFont-Specimen.jpg")
        zf.writestr("ChristmasLights-Font/README.txt", readme)
    tmp_zip.replace(ZIP_OUT)


if __name__ == "__main__":
    import json
    print(json.dumps(compile_font(), indent=2))
