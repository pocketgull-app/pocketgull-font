# Accessibility Commitment & Conformance Statement (`ACCESSIBILITY.md`)

**Project**: PocketGull Font Superfamily & Interactive Specimen Broadside (`v4.0.1`)  
**Steward**: The PocketGull Project Authors · PocketGull LLC ([font.pocketgull.app](https://font.pocketgull.app))  
**Standards Referenced**: W3C WCAG 2.2 (Levels AA & targeted AAA), EN 301 549 v3.2.1, Section 508, ISO/TR 11548 (8-Dot Braille), UNDRIP Articles 13/14/24

---

## 1. Our Commitment

PocketGull treats accessibility, neuro-ergonomics, and reading calm as primary engineering invariants rather than post-release add-ons. Whether someone is reading a bedside medication chart under glare, navigating our interactive specimen with a screen reader or voice control, typing with cerebellar ataxia or motor tremors, co-reading tactile Braille, or working in an Indigenous orthography, neither the typeface nor its documentation should get in their way.

---

## 2. Conformance Posture & Continuous Automated Verification

Every pull request and push to `main` runs automated accessibility and binary verification gates ([`test/lighthouse_and_wcag_audit.test.mjs`](test/lighthouse_and_wcag_audit.test.mjs), [`test/accessibility_and_neuro_ergonomics.test.mjs`](test/accessibility_and_neuro_ergonomics.test.mjs), and live Apple CoreText `XCTest` suites):

| Domain | Enforced Standard & Empirical Gate |
| :--- | :--- |
| **1. Web Specimen & Studios (`font.pocketgull.app`)** | Headless Chromium + **`axe-core`** CI gate enforcing **zero critical or serious WCAG 2.1 / 2.2 violations**, semantic landmarks (`<header>`, `<nav>`, `<main>`, `<section>`, `<footer>`), labeled interactive controls, and **WCAG 2.5.3 Label in Name** parity for Voice Control and Dragon NaturallySpeaking users. |
| **2. Contrast & Chromatic Environments (`WCAG 1.4.3 / 1.4.6`)** | High-contrast clinical typography (`>= 7:1` AAA target on primary copy) verified across **4 reading environments**: Dark ICU (`#070b12`), Warm Washi Paper (`#f5f0e6`), Clean Daylight (`#f8fafc`), and **650 nm Scotopic Red Night Mode** (rod-preserving dark adaptation). |
| **3. Motor, Ataxia & Tremor Ergonomics (`WCAG 2.1.1 / 2.5.5 / 2.5.8`)** | Full single-key and `Tab` / `Shift+Tab` keyboard operability with high-visibility `:focus-visible` rings, generous `44 × 44 CSS px` interactive hitboxes (including SVG world-map pins), zero required multi-key chording, zero fine-pointer hover traps, and zero timed session expirations. |
| **4. Cognitive Calm & Vestibular Safety (`WCAG 2.2.2 / 2.3.3`)** | Quiet Workshop editorial voice (zero coercive countdowns, dark patterns, or strobing alerts), structured chunking to limit working-memory fatigue, explicit Pause/Static controls on live waveforms and kinematic orbits, and automatic honoring of `@media (prefers-reduced-motion: reduce)`. |

---

## 3. Typographic & Native Platform Accessibility Features

| Capability | Coverage in `v4.0.1` |
| :--- | :--- |
| **Low Vision & Character Disambiguation** | Louise Sloan `5:1` optotype proportions (`LogMAR 0.0`), default-on ISMP disambiguation (`0̸` slashed zero, curved `l`, bilobe serifed `I`, `cv11` crossbar `Z`), and continuous `PocketGull-VF` optical axes (`opsz`, `APTR` aperture dilation, `BOUM` peripheral crowding relief, `SMRN`). |
| **Dyslexia & Reading Stability** | Asymmetric mirror-resistant bowls (`b/d`, `p/q`), baseline gravity (`GRAV`), and optional saccadic fixation anchors (`BION`) with zero layout reflow. |
| **Tactile & Visual Braille Co-Reading** | Complete **256-cell ISO/TR 11548 8-dot Braille** (`U+2800`–`U+28FF`) grounded at `y = 0` across all production cuts, plus `BRLS` (`40`–`96`) dot-diameter tuning in `PocketGull-VF` and explicit `Brai` declaration in the Apple `meta` (`dlng`/`slng`) table. |
| **Apple Dynamic Type & Multi-Script Shaping** | Native SwiftUI `@ScaledMetric` Dynamic Type scaling (`AX1`–`AX5`) via [`distribution/apple/swift/`](distribution/apple/swift/), `hhea`-locked vertical metrics (`1069 / -293 / 0`), and native zero-tofu shaping across **18+ global and Indigenous scripts** (including Canadian Syllabics, Cherokee, Duployan/Chinuk Pipa, Osage, Salishan combining marks, Indic conjuncts, Tibetan, Syriac, and Adlam Cursive RTL). |

---

## 4. Honest Boundaries & Known Limitations (Negative-Space Guarantees)

To prevent overclaiming and protect clinical, Deaf, and assistive-technology communities, PocketGull maintains strict boundaries:

1. **Not a Medical Device (Non-SaMD)**: PocketGull provides **passive optometric legibility and character disambiguation only**. It makes zero diagnostic, therapeutic, or clinical triage claims and never replaces Barcode Medication Administration (BCMA), pharmacist verification, or institutional Tall Man Lettering protocols.
2. **Not an Automated Sign-Language Translator**: `PocketGull-ASL` and `PocketGull-Sign-VF` provide static 2D fingerspelling notation for academic and pedagogical reference only; they do not capture 3D grammar, facial morphology, or spatial syntax and **never replace certified human Deaf interpreters**.
3. **Canvas Visualization Sub-Views**: Complex real-time `<canvas>` visualizations (such as the `#chromaticStage` multi-layer preview and `gvar` delta-vector canvas) pair visual rendering with text readouts (`aria-describedby` / live metric tables); we continuously expand structured keyboard and screen-reader equivalents for interactive studio canvases.
4. **Zero Telemetry & Complete Privacy**: Both the fonts and web studios run with **`0` tracking cookies, `0` behavioral analytics, and `0` assistive-technology fingerprinting**—using a screen reader, Voice Control, or reduced-motion preference is never logged or transmitted.

---

## 5. Reporting an Accessibility Barrier & Response SLA

If you encounter any barrier—whether in a glyph outline, screen-reader announcement, Voice Control label, keyboard focus path, contrast pairing, or documentation file—we want to fix it promptly:

1. **GitHub Plain-Markdown Issue Template (Screen-Reader & Keyboard Friendly)**:  
   [Open an Accessibility & Neuro-Ergonomic Barrier Report](https://github.com/pocketgull-app/pocketgull-font/issues/new?template=accessibility_feedback.md)
2. **Zero-Form Email Fallback (No GitHub Account Required)**:  
   If GitHub’s web interface presents a barrier with your assistive technology, email **dpo@pocketgull.app** directly with a brief note (plain text, voice-dictated notes, or screen recordings are all welcome).

### Remediation Targets
- **Acknowledgement**: Within **48 hours**.
- **Triage & Workaround**: Within **3 business days**.
- **Fix & Regression Test**: Blocking accessibility defects are treated at the same priority tier as security defects, targeting remediation on `main` within **7 business days** alongside an automated `axe-core` or `XCTest` regression check.
