# PocketGull v4.0.1 — Apple CoreText & Xcode Verification Specification

**Document ID**: `PG-APPLE-CORETEXT-SPEC-4.0.1`  
**Target Engines**: Apple CoreText (macOS 12+, iOS 15+, iPadOS 15+, watchOS 8+, tvOS 15+, visionOS 1+), TextKit 2, SwiftUI, Xcode 15/16+  
**Companion Test Suite**: [`swift/Tests/PocketGullFontTests/PocketGullCoreTextTests.swift`](swift/Tests/PocketGullFontTests/PocketGullCoreTextTests.swift) (`12` forensic CoreText XCTests)  
**Source Binaries Audited**: `fonts/ttf/` (`v4.0.1`, commit `b0ea1d23`, authoritative foundry root)

---

## 1. Verified Binary & Table Baseline (`v4.0.1`)

All metrics below were empirically extracted directly from the production `v4.0.1` `fonts/ttf/` binaries using `fontTools` and live Apple CoreText (`CTFont`):

| Binary File | PostScript (`nameID 6`) | Glyphs | Size | SHA-256 (Prefix) | `cmap` Formats | Platform 1 (`Mac`) Names | CoreText `hhea` Metrics |
| :--- | :--- | ---: | ---: | :--- | :---: | :---: | :---: |
| `PocketGull-Regular.ttf` | `PocketGull-Regular` | `16,477` | `4.46 MiB` (`4.68 MB`) | `6c925eceb586...` | `4 + 12` | `false` *(modern Win/Unicode)* | `1069 / -293 / 0` |
| `PocketGull-Bold.ttf` | `PocketGull-Bold` | `16,477` | `4.51 MiB` (`4.73 MB`) | `5337e6235520...` | `4 + 12` | `false` | `1069 / -293 / 0` |
| `PocketGull-Micro.ttf` | `PocketGull-Micro` | `8,549` | `2.43 MiB` (`2.55 MB`) | `fc8111d5fca0...` | `4 + 12` | `false` | `1069 / -293 / 0` |
| `PocketGullMono-Regular.ttf` | `PocketGullMono-Regular` | `6,870` | `1.09 MiB` (`1.15 MB`) | `1475b0d91a83...` | `4 + 12` | `false` | `1069 / -293 / 0` |
| `PocketGull-VF.ttf` | `PocketGull-VF` | `8,750` | `18.47 MiB` (`19.37 MB`) | `1400b5491345...` | `4 + 12` | `false` | `1069 / -293 / 0` |

### CoreText Structural Notes
- **Zero Vertical Line-Height Drift (`hhea` Priority)**: `OS/2.sTypoAscender` (`1069`), `sTypoDescender` (`-293`), and `sTypoLineGap` (`0`) match `hhea.ascent`, `hhea.descent`, and `hhea.lineGap` identically. Although `v4.0.1` expanded `OS/2.usWinDescent` to `1107` to prevent GDI clipping on deep Indic/Tibetan stacked subjoined conjuncts, live `CTFontGetAscent` / `CTFontGetDescent` verification confirms Apple CoreText binds strictly to `hhea` (`1069 / -293 / 0`) with zero UI line-height inflation.
- **No Legacy Mac Roman `name` Table**: All cuts use Platform 3 (UTF-16BE) English records only (`has_mac_names: false`), conforming to OpenType 1.8+ and Fontbakery best practices; CoreText on macOS 10.12+ / iOS 10+ resolves these natively.
- **Family Grouping (`nameID 16`)**: `PocketGull-Micro.ttf` sets `nameID 16 = "PocketGull"` and `nameID 17 = "Micro"`, so Apple Font Book and iOS Fonts cleanly group it under the `PocketGull` family alongside `Regular` and `Bold`.
- **Zero AAT Legacy Tables (`morx`/`kerx`/`trak`)**: Shaping relies exclusively on standard OpenType `GSUB`/`GPOS`. In CoreText, features MUST be activated via **`kCTFontOpenTypeFeatureTag`** (`CTFeatureOpenTypeTag`) and **`kCTFontOpenTypeFeatureValue`** (`CTFeatureOpenTypeValue`) rather than legacy AAT numeric selectors.

---

## 2. Verification Domain 1: 16-Axis Variable Font (`PocketGull-VF.ttf`) in CoreText

`PocketGull-VF.ttf` (`v4.0.1`) includes `fvar`, `gvar`, `HVAR`, `MVAR`, `BASE`, `avar`, and `STAT`. CoreText addresses axes by big-endian 32-bit FourCC integer inside `kCTFontVariationAttribute`:

| # | Axis Tag | CoreText FourCC (`UInt32`) | Axis Name (`fvar`) | Min | Default | Max | Clinical / Apple Platform Role |
| :-: | :---: | :---: | :--- | ---: | ---: | ---: | :--- |
| 1 | `wght` | `0x77676874` | Weight | `100` | `400` | `900` | Dynamic Bold Text / Vision Pro legibility |
| 2 | `wdth` | `0x77647468` | Width | `75` | `100` | `100` | Apple Watch compact complication fitting |
| 3 | `slnt` | `0x736C6E74` | Slant | `-10.5` | `0` | `0` | Oblique emphasis without italic font swap |
| 4 | `opsz` | `0x6F70737A` | Optical Size | `6` | `14` | `72` | Synced to `@ScaledMetric` Dynamic Type size |
| 5 | `SOFT` | `0x534F4654` | Felt Cushion | `0` | `0` | `1` | Pediatric & low-anxiety tactile rounding |
| 6 | `THRM` | `0x5448524D` | Thermal Bleed Inset | `0` | `0` | `1` | Thermal wristband & pharmacy label printing |
| 7 | `APTR` | `0x41505452` | ETDRS Aperture Dilation | `0` | `0` | `1` | Low-vision & visionOS glass anti-shimmer |
| 8 | `SMRN` | `0x534D524E` | ISMP Disambiguation Intensity | `0` | `0` | `1` | Continuous `1/l/I` & `0/O` clinical clarity |
| 9 | `HLNG` | `0x484C4E47` | Happy & Healing Restorative Tone | `0` | `0` | `1` | Bedside discharge & recovery interfaces |
| 10 | `BION` | `0x42494F4E` | Bionic Fixation Anchor | `0` | `0` | `1` | Saccade anchoring for reading fatigue |
| 11 | `GRAV` | `0x47524156` | Dyslexia Baseline Gravity | `0` | `0` | `1` | Weighted baseline stability (`b/d`, `p/q`) |
| 12 | `BOUM` | `0x424F554D` | Herman Bouma Margin | `0` | `0` | `1` | Peripheral crowding relief in low vision |
| 13 | `CHIS` | `0x43484953` | Chisel Nib Angle | `0` | `0` | `45` | High-contrast signage & editorial headers |
| 14 | `NUQT` | `0x4E555154` | Nuqta Anti-Clotting | `0` | `0` | `1` | Diacritic & dot separation at small sizes |
| 15 | `INUK` | `0x494E554B` | Inuktitut Apex Acuity | `0` | `0` | `1` | Sharp triangular syllabic apices on Retina |
| 16 | `BRLS` | `0x42524C53` | Braille Tactile Elevation | `40` | `78` | `96` | Co-reading Braille dot diameter tuning |

### CoreText VF Guardrails & Known Constraints
1. **Memory Budget Split**: At `18.47 MiB` (`19.37 MB`), `PocketGull-VF.ttf` should NOT be bundled into **WidgetKit** extensions (`30 MB` hard Jetsam kill limit) or watchOS complications. The Swift Package splits `PocketGullClinicalCore` (static only) from `PocketGullFont` (adds `VF`).
2. **`BASE` & `MVAR` Stability (`v4.0.1`)**: `PocketGull-VF.ttf` exposes both `BASE` and `MVAR` tables to CoreText while holding vertical ascent/descent metrics anchored at `1069 / -293` across default and clinical presets—preventing line-box vertical bouncing during SwiftUI animations.
3. **`opsz` Auto-Tracking**: CoreText can implicitly bind `opsz` to point size unless overridden; `PocketGullVariableModifier` explicitly synchronizes `opsz` to `@ScaledMetric` (`syncOpticalSize: true`) so Dynamic Type scaling stays deterministic.

---

## 3. Verification Domain 2: Salishan `GPOS` (`mark` / `mkmk`) Empirical Audit

Following the **CoreText & OpenType 1.9 Polish Pass** ([`scripts/coretext_opentype_polish.py`](../../scripts/coretext_opentype_polish.py)), full Salishan & Pan-Tribal `mark` + `mkmk` positioning is now active across **all 5 Apple cuts** on both `DFLT` and `latn`:

| Cut (`fonts/ttf/`) | `GPOS` Features | `GPOS` Script Tags | Salishan `mark` / `mkmk` Status | CoreText Status |
| :--- | :--- | :--- | :--- | :--- |
| **`PocketGullMono-Regular.ttf`** | `mark`, `mkmk` | `DFLT`, `cyrl`, `grek`, `latn` | Full (`1,788` bases / `228` marks + `mkmk`) | **PASS** — Verified live on macOS |
| **`PocketGull-Regular.ttf`** | `kern`, `mark`, `mkmk` | `DFLT`, `latn` | Full Salishan + Pan-Tribal (`42` bases × `11` marks + `9` `mkmk`) | **PASS** — Verified live on macOS |
| **`PocketGull-Bold.ttf`** | `kern`, `mark`, `mkmk` | `DFLT`, `latn` | Full Salishan + Pan-Tribal (`42` bases × `11` marks + `9` `mkmk`) | **PASS** — Verified live on macOS |
| **`PocketGull-Micro.ttf`** | `abvm`, `blwm`, `kern`, `mark`, `mkmk` | `DFLT`, `latn`, `arab`, Indic, `thai` | Full Salishan + Pan-Tribal + explicit `latn` + `+14 UPM` `o+l` kern | **PASS** — Verified live on macOS |
| **`PocketGull-VF.ttf`** | `kern`, `mark`, `mkmk` | `DFLT`, `latn` | Full Salishan + Pan-Tribal (`42` bases × `11` marks + `9` `mkmk`) | **PASS** — Verified live on macOS |

### CoreText Verification Strings
- **Salishan / Lushootseed Probe String**: `"x\u{030C} k\u{0313} q\u{0313} \u{019B}\u{0313} q\u{02B7} c\u{0313}"` (`x̌ k̓ q̓ ƛ̓ qʷ c̓`)
- **Stacked Nasal/Tone Probe String**: `"a\u{0328}\u{0301} e\u{0328}\u{0301} i\u{0328}\u{0301} o\u{0328}\u{0301}"` (`ą́ ę́ į́ ǫ́`, `>= 120 UPM` stacked `mkmk` clearance)

---

## 4. Verification Domain 3: `uni202E.guard` & Trojan Source Behavior in CoreText / Xcode

| Codepoint | Unicode Name | General Category | `v4.0.0` Mapped Glyph (Mono / Proportional) | Geometry (`bbox` / Advance) | CoreText / Xcode Rendering Behavior |
| :--- | :--- | :---: | :--- | :---: | :--- |
| `U+115F`, `U+1160` | Hangul Choseong/Jungseong Filler | `Lo` *(Letter)* | `uni202E.guard` / `uni115F` | `4` contours, `[40,80,560,620]`, `600 UPM` | **Visible `[!]` rendered unconditionally** in Xcode, Terminal, Safari, SwiftUI. |
| `U+3164`, `U+FFA0` | Hangul / Halfwidth Filler | `Lo` *(Letter)* | `uni202E.guard` / `uni115F` | `4` contours, `[40,80,560,620]`, `600 UPM` | **Visible `[!]` rendered unconditionally** in CoreText & TextKit 2. |
| `U+202A`–`U+202E` | BiDi Embedding & Overrides (`RLO`) | `Cf` (`Default_Ignorable`) | `uni202E.guard` / `uni115F` | `4` contours, `[40,80,560,620]`, `600 UPM` | **Present in raw `cmap`** (`CTFontGetGlyphsForCharacters` succeeds), **suppressed during `CTLine` shaping** by CoreText’s `Default_Ignorable` filter. Use `PocketGullUnicodeGuard.materializeHiddenGuards(in:)` in host apps. |
| `U+2066`–`U+2069` | BiDi Isolates (`LRI`/`RLI`/`FSI`/`PDI`) | `Cf` (`Default_Ignorable`) | `uni202E.guard` / `uni115F` | `4` contours, `[40,80,560,620]`, `600 UPM` | Same as above: raw `cmap` mapped; CoreText suppresses at shaping layer. |
| `U+200C`, `U+200D` | `ZWNJ` / `ZWJ` | `Cf` | `uni200B.zw` | `0` contours, `0 UPM` advance | **Preserved cleanly** — Apple multi-person emoji (`👨‍👩‍👧`), flags, Persian & Indic joiners render intact. |
| `U+E0001`, `U+E0100` | Unicode Tags / `VS17` | `Cf` / `Mn` | *(unmapped `null` in `v4.0.0`)* | — | **Logged for `v4.1.0`**: Map `U+E0000`–`U+E007F` to `uni202E.guard` in `PocketGullMono` only (leaving proportional cuts mapped to `uni200B.zw` so subdivision flags work). |

---

## 5. Verification Domain 4: OpenType `GSUB` Feature Availability Matrix

CoreText silently ignores unsupported `kCTFontOpenTypeFeatureTag` values, so the `.ismpClinical` SwiftUI preset is safe across all cuts; exact binary coverage is:

| Feature Tag | Clinical Purpose | `Regular` | `Bold` | `Micro` | `Mono` | `VF` |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| `zero` / `cv08` | Slashed zero (`0̸` vs `O`) | ✅ | ✅ | ✅ | ✅ | ✅ |
| `cv05` | Curved foot lowercase `l` | ✅ | ✅ | ✅ | *(default in `cmap`)* | ✅ |
| `ss02` | Bilobe serif capital `I` | ✅ | ✅ | ✅ | *(default in `cmap`)* | ✅ |
| `cv11` | Crossbar slashed `Z` / `z` | ✅ | ✅ | ⚠️ *(v4.1.0)* | ✅ | ✅ *(added in `v4.0.1`)* |
| `tnum` | Tabular fixed-width numerals | ✅ | ✅ | ✅ | ✅ | ✅ |
| `cv09` / `ss07` | Philocardia heart tittles / punctuation | ✅ | ✅ | ✅ | ✅ | ✅ |

---

## 6. Live macOS & Xcode Execution Protocol (MacBook Air / CI Runner)

When running live verification on macOS (`Xcode 15+` or Swift `5.9+` toolchain):

```bash
# 1. Regenerate verified resources & mobileconfig from authoritative fonts/ttf/
python3 distribution/apple/build_apple_bundle.py

# 2. Execute live CoreText XCTest verification suite (12 forensic test groups)
cd distribution/apple/swift
swift test --verbose

# 3. Optional: Sign PocketGull.mobileconfig with an Apple Developer ID certificate for hospital MDM
# security cms -S -N "Developer ID Application: PocketGull LLC" \
#   -i distribution/apple/PocketGull.mobileconfig \
#   -o distribution/apple/PocketGull-Signed.mobileconfig
```

### Visual Specimen Verification Checklist (Xcode & Simulator)
1. **Xcode Editor (`PocketGullMono-Regular`)**: Open a Swift file containing `let x = "a\u{3164}b"` and verify the `600 UPM` `[!]` badge renders with zero column shear against surrounding ASCII code.
2. **iOS / visionOS Simulator (Dynamic Type `AX5`)**: Preview `MedicationRowView` at `extraExtraExtraLarge` (`AX5`) and confirm `.pocketGullClinical()` preserves slashed zero (`0̸`), curved `l`, and serifed `I` while scaling smoothly.
3. **Apple Watch Ultra Simulator (Night Mode / 650 nm Red)**: Render `PocketGull-Micro` and `PocketGullMono-Regular` at `11pt`–`13pt` on `#000000` background with `#FF3B30` / `#F43F5E` scotopic red and confirm zero stroke dropout.
4. **Font Book / iOS Settings Profile Check**: Install `PocketGull.mobileconfig` via AirDrop or Safari on iPhone/iPad, confirm `Settings → General → VPN & Device Management` displays `"PocketGull Clinical Font Superfamily (v4.0.0)"`, and verify all 4 cuts appear in **Pages** and **Keynote**.

---

## 7. Live macOS 27.3 / Xcode 27.2 Verification Log (`2026-11-28` · CoreText & OpenType 1.9 Polish)

Executed live on Apple Silicon (`arm64`, **macOS 27.3 Build 26C5035r**, **Xcode 27.2 Build 27B52**, **Apple Swift 6.4.2**) after applying [`scripts/coretext_opentype_polish.py`](../../scripts/coretext_opentype_polish.py):

| Check | Command / Target | Result |
| :--- | :--- | :--- |
| **Apple Profile Lint** | `plutil -lint distribution/apple/PocketGull.mobileconfig` | **PASS (`OK`)** |
| **Native CoreText XCTest** | `swift test` (`PocketGullCoreTextTests`, **9** forensic assertions) | **PASS (`9 / 9`, `0.041 s`)** |
| **Cross-Platform Xcode Build Matrix** | `xcodebuild build -scheme PocketGullFont` across `macOS`, `iOS`, `watchOS`, `visionOS`, `tvOS` + lean `PocketGullClinicalCore` (`watchOS`) | **PASS (`6 / 6` SDKs, `0` errors, `0` warnings)** |
| **Live CoreText Specimen Render** | `1800 × 1320` Retina PNG (`CoreText` + `CoreGraphics`) | **PASS** — Visually verified before & after |

### CoreText & OpenType 1.9 Invariants Verified Live on macOS
1. **`STAT` Integrity (`PASS`)**: `PocketGull-Bold.ttf` `elidedFallbackNameID` resolves to `"Regular"`; `Regular` and `VF` use Format 3 (`wght=400` → `LinkedValue=700.0`) for native Pages/Keynote `⌘B` style linking; `PocketGull-Micro.ttf` exposes `opsz=8.0 ("Micro")`.
2. **Apple `meta` & `OS/2` Bitmasks (`PASS`)**: Live `CTFontCopyTable(..., 'meta', [])` verified `dlng`/`slng`/`Brai` across all 5 cuts; `OS/2.ulUnicodeRange3` now sets Ethiopic (Bit 75), Cherokee (Bit 76), Canadian Syllabics (Bit 77), and Braille (Bit 82); `Bold` sets `panose.bWeight = 8`.
3. **Full-Axis `opsz` & `BRLS` (`PASS`)**: Live CoreText advances confirmed `adv(opsz=72) < adv(opsz=14) < adv(opsz=6)` on `'H'` (`7,631` glyphs) and `adv(BRLS=40) < adv(BRLS=78) < adv(BRLS=96)` on `'⣿'` (`279` glyphs), with rebuilt `HVAR == gvar` and `0px` `THRM` reflow.
4. **Salishan `GPOS` & Micro Balance (`PASS`)**: All 5 cuts shape `x̌ k̓ q̓ ƛ̓` and stacked `ą́ ę́ į́ ǫ́` with zero system-font fallback; `PocketGull-Micro` `"Metoprolol"` / `"Atenolol"` renders with balanced `'o'` RSB (`61 UPM`) and `+14 UPM` `o+l` kerning.
5. **Minor Visual Note for `v4.1.0`**: `PocketGull-VF.ttf`'s existing `U+0313` glyph outline is taller/more slanted than `Regular`/`Bold`'s compact glottal comma; consider harmonizing its contour weight in `v4.1.0`.

---

## 8. Live macOS `v4.0.1` (`b0ea1d23`) CoreText & Multilingual Shaping Verification Log (`2026-12-13`)

Executed live on Apple Silicon (`arm64e`) against `v4.0.1` (`main` @ `b0ea1d23`):

| Check | Command / Target | Result |
| :--- | :--- | :--- |
| **Apple Profile Lint & CMS Decode** | `security cms -D` + `plutil -lint` on `PocketGull-Signed.mobileconfig` (`18 MB`) & `PocketGull-Mono-Signed.mobileconfig` (`1.6 MB`) | **PASS (`OK`)** |
| **Expanded Native CoreText XCTest** | `swift test` (`PocketGullCoreTextTests`, **12** forensic test methods) | **PASS (`12 / 12`, `0.071 s`)** |
| **18-Script World & Indigenous Shaping** | `PocketGull-Regular` & `PocketGull-Bold` (`16,477` glyphs): Devanagari, Bengali, Gujarati, Gurmukhi, Tamil, Oriya, Sinhala, Thai, Lao, Khmer, Myanmar, Tibetan, Syriac RTL, **Adlam Cursive RTL**, Canadian Syllabics, Cherokee, Duployan/Chinuk Pipa, Salishan | **PASS (`36 / 36` pairs, `0` system-font fallbacks, `0` `.notdef`)** |
| **VF `BASE` / `MVAR` / `STAT` & `cv11`** | `CTFontCopyTable` + `.ismpClinical` (`0Z`) on `PocketGull-VF` (`8,750` glyphs) | **PASS** |
| **`PocketGull-Icons v4.200` CoreText Smoke** | `CTFont` registration (`617` glyphs), 2-axis `fvar` (`wght × THRM`), `COLR`+`CPAL`, OpenType `liga` collapsing (`bolt`, `crest_shield`, `era_1790` → `1` glyph) | **PASS** |


