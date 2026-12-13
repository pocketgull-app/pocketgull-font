# PocketGull v4.0.1 — Apple Accessibility, Health & CoreText Technical Brief

**Prepared for**: Apple Accessibility, Health/CareKit, Multilingual Typography & CoreText Engineering Teams  
**Author**: The PocketGull Project Authors · PocketGull LLC ([ORCID pocketgull-authors](https://font.pocketgull.app))  
**Release**: `v4.0.1` (`43` production OpenType/TrueType cuts · `1000 UPM`)  
**Licensing**: Fonts **SIL Open Font License 1.1 (Zero Reserved Font Names)** · Swift Package **Apache 2.0**  
**Source & Specimen**: [github.com/pocketgull-app/pocketgull-font](https://github.com/pocketgull-app/pocketgull-font) · [font.pocketgull.app](https://font.pocketgull.app)

---

## Executive Summary

**PocketGull** is an open-source clinical sans-serif, optical micro, display, and `600 UPM` telemetry monospace font superfamily designed to pair humanist stroke warmth with life-critical legibility. It does not seek to replace **San Francisco (`SF Pro`)** as Apple’s system brand voice; instead, it offers an immediately deployable, zero-royalty open-source companion across **4 concrete surfaces** where Apple’s ecosystem can directly benefit:

| Apple Surface | Current Gap | PocketGull v4.0.1 Contribution |
| :--- | :--- | :--- |
| **1. Health, watchOS & CareKit** | Neo-grotesque defaults (`SF Pro` / `SF Compact`) blur `I` / `l` and `0` / `O` unless apps manually configure stylistic sets. | **Default-on ISMP disambiguation** (`0̸`, curved `l`, serifed `I`, crossbar `Z`), Louise Sloan 5:1 optotypes, `PocketGull-Micro`, and fixed `600 UPM` `PocketGullMono` suited to Apple Watch Ultra’s 650 nm red Night Mode. |
| **2. Accessibility & visionOS** | No built-in optotypically calibrated low-vision/dyslexia-resilient family with unified Braille co-reading and spatial-glass anti-shimmer axes. | Asymmetric `b/d` & `p/q` bowls, **256-cell ISO/TR 11548 8-dot Braille** (`U+2800`–`U+28FF`) grounded at `y = 0` across all 41 cuts, pedagogical `PocketGull-ASL` / `-Sign-VF`, and 16-axis `PocketGull-VF` (`APTR`, `SMRN`, `BOUM`, `GRAV`). |
| **3. Indigenous & Global Scripts** | Residual tofu gaps and diacritic collisions for sovereign North American and global orthographies in system fallback. | **UNDRIP-compliant** (Articles 11, 13, 14, 24, 31) native coverage for **Duployan / Chinuk Pipa (`143`)**, **Canadian Syllabics (`640`)**, Salishan combining marks, Cherokee (`92`), Ethiopic (`358`), **Adlam Cursive RTL**, Indic conjuncts (Devanagari, Bengali, Gujarati, Gurmukhi, Tamil, Oriya, Sinhala), SE-Asian/Tibetan/Syriac scripts, Vai (`300`), and Neo-Tifinagh (`59`). |
| **4. `FontParser` Security & Xcode** | Legacy TrueType bytecode VMs and malformed SFNT tables drive high-severity zero-click font CVEs (`CVE-2021-30860`, `CVE-2025-43400`). | **Inert zero-VM binary architecture**: `instructionLength = 0`, zero `fpgm`/`prep`/`cvt `/`Wasm` tables, `loca[i] % 2 == 0`, cleared bit-7 flags, flat depth-1 composites, W3C OTS 100% pass, and visible `[!]` spoofing guards (`uni202E.guard`) preserving Apple `ZWJ` emoji. |

---

## 1. Clinical Safety Without Regulatory Friction (Strict Non-SaMD Posture)

PocketGull enforces a formal **Negative Space Invariant** so Apple Health, CareKit, ResearchKit, and hospital iPad deployments incur zero FDA SaMD or privacy compliance friction:

- **Not a Medical Device (SaMD)**: Passive optometric legibility and character disambiguation only—zero diagnostic claims, triage heuristics, or automated dosage computation. Typography never replaces Barcode Medication Administration (BCMA), pharmacist verification, or Tall Man Lettering protocols.
- **Not an Automated ASL Translator**: `PocketGull-ASL` and `PocketGull-Sign-VF` provide static 2D academic fingerspelling notation for Deaf/Hard-of-Hearing pedagogy; they never replace certified human Deaf interpreters.
- **Zero Telemetry / Zero PHI Egress**: 100% offline, self-contained `.ttf` assets and zero-dependency Swift Package—zero network calls, analytics, or font phone-home endpoints.
- **Patient Anxiety De-Escalation**: Derived from tactile felt-marker lettering on cardstock rather than sterile industrial grotesques, with optional **Philocardia heart tittles** (`cv09` / `ss07`) on `i`/`j` at `0.000` layout shift for pediatric care.

---

## 2. Empirical Security & Binary Hygiene Snapshot (`v4.0.1`)

Every font distributed in the Apple bundle (`distribution/apple/`) is verified prior to packaging against PocketGull’s zero-VM security gate:

| Cut (`fonts/ttf/`) | PostScript Name | Glyphs | VM Tables (`fpgm`/`prep`/`cvt `/`Wasm`) | `loca` Odd Offsets | Max `instructionLength` | Max Composite Depth | CoreText `hhea` Metrics |
| :--- | :--- | ---: | :---: | :---: | :---: | :---: | :---: |
| `PocketGull-Regular.ttf` | `PocketGull-Regular` | `16,477` | `0` (None) | `0` | `0` | `1` (Flat) | `1069 / -293 / 0` |
| `PocketGull-Bold.ttf` | `PocketGull-Bold` | `16,477` | `0` (None) | `0` | `0` | `1` (Flat) | `1069 / -293 / 0` |
| `PocketGull-Micro.ttf` | `PocketGull-Micro` | `8,549` | `0` (None) | `0` | `0` | `1` (Flat) | `1069 / -293 / 0` |
| `PocketGullMono-Regular.ttf` | `PocketGullMono-Regular` | `6,870` | `0` (None) | `0` | `0` | `1` (Flat) | `1069 / -293 / 0` |
| `PocketGull-VF.ttf` | `PocketGull-VF` | `8,750` | `0` (None) | `0` | `0` | `1` (Flat) | `1069 / -293 / 0` |

---

## 3. Immediate Evaluation & Adoption Channels for Apple Teams

1. **Downloadable System Fonts Catalog (macOS / iOS / iPadOS / visionOS)**: Because PocketGull uses **SIL OFL 1.1 with Zero Reserved Font Names** and clean `OS/2.fsType = 0x0000` (*Installable Embedding*), Apple can include selected cuts in its on-demand CoreText font catalog without proprietary royalties or renaming constraints.
2. **Swift Package Manager (`distribution/apple/swift/`)**: Ready-to-run zero-dependency Swift Package exposing both `PocketGullFont` (5 cuts including 16-axis VF) and lean `PocketGullClinicalCore` (`~8.5 MB` static-only for watchOS and WidgetKit) with `@ScaledMetric` Dynamic Type modifiers (`.pocketGullClinical()`, `.pocketGullTelemetry()`, `.pocketGullSpatialGlass()`).
3. **MDM & Clinical Fleet Deployment (`distribution/apple/PocketGull.mobileconfig`)**: Validated Apple `com.apple.font` configuration profile (`17.94 MiB`, 4 clinical static cuts) ready for Apple Business Manager, Jamf Pro, and hospital iPad fleets—plus a `1.57 MiB` mono-only option via `build_apple_bundle.py --mono-only`.
4. **Native CoreText Test Harness**: Automated 12-test XCTest verification suite (`swift test`) auditing PostScript resolution, all 16 `fvar` axes, ISMP `GSUB` activation, `600 UPM` fixed pitch, `hhea` vertical metrics stability, 18-script world/Indigenous shaping without system fallback, VF `BASE`/`MVAR`/`STAT` + `cv11`, and Trojan Source guard behavior directly against Apple’s live CoreText engine (see [CORETEXT_XCODE_VERIFICATION_SPEC.md](CORETEXT_XCODE_VERIFICATION_SPEC.md)).
