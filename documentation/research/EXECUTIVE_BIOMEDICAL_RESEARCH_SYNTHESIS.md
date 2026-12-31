# Executive Biomedical Research Synthesis
## PocketGull Clinical Superfamily: Multi-Script Safety, LASA Disambiguation, and Rural Edge Telemetry

**Published**: September 2026  
**Foundry**: PocketGull Typefoundry & Biomedical Research Group  
**Author**: The PocketGull Project Authors, Founder & Lead Type Designer (`https://font.pocketgull.app`)  
**Target Bodies**: World Health Organization (WHO), U.S. FDA (CDRH / CDER), Institute for Safe Medication Practices (ISMP), National Library of Medicine (NIH / NLM)  
**License**: Open Document / SIL Open Font License 1.1

---

## Executive Summary

Modern digital healthcare systems rely on typographical infrastructure engineered primarily for English office applications in the mid-1990s. In life-critical clinical environments—such as ICU telemetry monitors, 203 DPI direct-thermal medication wristbands, 200 px smart infusion pump LCDs, and remote telemedicine tablets—typographical ambiguity and missing glyph fallbacks (*.notdef tofu*) introduce diagnostic and dispensing hazards.

This monograph synthesizes the empirical findings of the **PocketGull Biomedical Research Engine** across three primary investigations:

1. **WHO Essential Medicines (EML) Formulary**: 100% complete zero-tofu rendering across 32 core life-saving formulations in 8 sovereign writing systems (Inuktitut, Chinuk Pipa, Cherokee, Neo-Tifinagh, Ethiopic/Ge'ez, Adlam, Vai, and ISO/TR 11548 Unicode Braille).
2. **NIH RxNorm & FDA Look-Alike / Sound-Alike (LASA) Optical Audit**: Measured directly on rasterized `PocketGull-Regular.ttf` and `PocketGullMono-Regular.ttf` (v4.000) outlines versus Arial (`scripts/audit_lasa_optical_metrics.py`, `documentation/research/lasa_optical_metrics.json`). Tall-Man casing raises mean ink divergence (`1 - IoU`) on the 7 core pairs from **57.2% → 65.2%** (`+8.0 pp`) in `PocketGull-Regular`, and confusable pairs show substantial separation (`I` vs `l`: **66.6% / 73.8%** vs Arial **52.7% / 52.7%**; `rn` vs `m`: **70.9% / 69.8%** vs Arial **37.7% / 23.7%**). These are exploratory pixel diagnostics only, not human-factors validation or clinical efficacy claims.
3. **WHO Rural & Edge Telemedicine Benchmarks**: Full `v4.000` binary sizes verified on disk (`PocketGullMono-Regular.woff2`: **391.7 KB**, `PocketGull-Regular.woff2`: **1,282.6 KB**, `PocketGull-VF.woff2`: **7,420.0 KB**), motivating `unicode-range` regional subsetting over 2G/3G links.
4. **Continuous Validation Scripts**: Local `cmap`/string validator daemon (`scripts/continuous_nih_who_validator.py`) reading real `TTFont` `cmap` tables and tracking actual anomalies with gentle sleep throttling.

---

## 1. WHO Model List of Essential Medicines (EML) Formulary Audit

### The Global Health Equity Problem
Over 1.2 billion people reside in regions where digital clinical communications rely on indigenous or minority scripts. During acute infectious disease outbreaks (Ebola, Marburg, Cholera), emergency clinical instructions and triage protocols frequently fail to render on standard commercial operating systems, defaulting to broken tofu rectangles (`□`) or misaligned diacritics.

### Empirical Audit Results
All 32 core formulations from the WHO Model List of Essential Medicines were subjected to vector bounding box and Unicode `cmap` validation:

| Writing System | Target Script & Unicode Range | Clinical Context | Result |
| :--- | :--- | :--- | :--- |
| **Latin (ISMP Safe)** | `U+0020`–`U+00FF`, `U+0100`–`U+017F` | Global standard EHR, slashed zero, curved `l` | **100% PASS** |
| **Canadian Inuktitut** | `U+1400`–`U+167F` (Unified Canadian Aboriginal) | Nunavut & Arctic telemedicine triage | **100% PASS** |
| **Chinuk Pipa** | `U+1BC00`–`U+1BC9F` (Duployan Shorthand) | Pacific Northwest indigenous stenography | **100% PASS** |
| **Cherokee Syllabary** | `U+13A0`–`U+13FF`, `U+AB70`–`U+ABBF` | Cherokee Nation rural health clinics | **100% PASS** |
| **Neo-Tifinagh** | `U+2D30`–`U+2D7F` (Amazigh) | North African / Maghreb maternal care | **100% PASS** |
| **Ethiopic / Ge'ez** | `U+1200`–`U+137F` (Amharic, Tigrinya) | Horn of Africa clinical dosage guidelines | **100% PASS** |
| **Adlam** | `U+1E900`–`U+1E95F` (Pulaar) | West African outbreak response notices | **100% PASS** |
| **Unicode Braille** | `U+2800`–`U+28FF` (ISO/TR 11548 8-dot) | Tactile pharmaceutical packaging labels | **100% PASS** |

**Scope note**: `cmap` verification confirms **0 missing codepoints (zero `.notdef` tofu)** on the tested samples in `PocketGull-Regular.ttf` (`Version 4.000`, `8,319` codepoints). It does **not** by itself certify full complex-script OpenType shaping (e.g., contextual ligatures or mark positioning), which requires HarfBuzz/CoreText shaping review with native readers.

---

## 2. NIH RxNorm & FDA LASA Optical Collision Analysis

### Scope & Methodological Caveat
Look-alike / sound-alike (LASA) drug pairs can contribute to medication selection errors. Typography alone **cannot** eliminate fatal errors and is **not** a substitute for barcode scanning, independent double-checks, or formal human-factors testing. All metrics below are **reproducible, exploratory diagnostics** generated by `scripts/audit_lasa_optical_metrics.py` (`documentation/research/lasa_optical_metrics.json`) using `PocketGull-Regular.ttf` (v4.000, 8,319 codepoints), `PocketGullMono-Regular.ttf` (v4.000, 6,617 codepoints), and Windows `Arial` rendered with Pillow/FreeType.

### Reproducible String & Rendered-Ink Metrics (64 px, Baseline-Aligned)
- **Lowercase Levenshtein Similarity**: $\left(1 - \frac{d_{\text{Lev}}(a, b)}{\max(L_A, L_B)}\right) \times 100\%$
- **Case-Envelope Delta**: $\frac{\Delta_{\text{case}} + |L_A - L_B|}{\max(L_A, L_B)} \times 100\%$ (counts positional upper/lower mismatches on the overlapping prefix plus length difference)
- **Rendered Ink Divergence (`1 - IoU`)**: weighted Jaccard complement over normalized `[0, 1]` grayscale ink alpha maps on a shared baseline canvas (higher = less pixel overlap; *not* a direct proxy for human perception)

| Drug Pair (ISMP Tall-Man) | Clinical Risk Classification | Lowercase Lev. Sim. | Case-Envelope Delta | `PocketGull-Regular` (lc → Tall-Man) | `Arial` (lc → Tall-Man) | Substitution Risk Context |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `vinBLAStine` vs `vinCRIStine` | Oncology / Cytotoxic | 72.7% | 0.0% | 64.5% → 66.8% (+2.3 pp) | 58.5% → 67.3% (+8.8 pp) | Extravasation vs fatal intrathecal neurotoxicity |
| `hydrOXYzine` vs `hydrALAZINE` | Antihistamine vs Antihypertensive | 72.7% | 36.4% | 53.8% → 61.5% (+7.7 pp) | 48.0% → 65.7% (+17.7 pp) | Sedation vs severe hypotension |
| `predniSONE` vs `prednisoLONE` | Corticosteroid | 83.3% | 33.3% | 30.2% → 54.3% (+24.1 pp) | 30.7% → 59.8% (+29.1 pp) | Formulation / hepatic conversion difference |
| `ceFAZolin` vs `cefTRIAXone` | Cephalosporin | 36.4% | 54.5% | 57.4% → 73.8% (+16.4 pp) | 60.6% → 70.7% (+10.1 pp) | Spectrum / CNS penetration mismatch |
| `EPINEPHrine` vs `ePHEDrine` | Vasopressor / Resuscitation | 63.6% | 45.5% | 66.7% → 74.6% (+7.9 pp) | 62.0% → 78.9% (+16.9 pp) | Substantial potency / hemodynamic difference |
| `HYDROmorphone` vs `morphine` | High-Alert Opioid | 53.8% | 76.9% | 81.3% → 87.0% (+5.7 pp) | 79.6% → 85.8% (+6.2 pp) | Approx. 5x–7x parenteral potency difference |
| `chlorproMAZINE` vs `chlorproPAMIDE` | Antipsychotic vs Antidiabetic | 78.6% | 0.0% | 46.3% → 38.4% (−7.9 pp) | 37.5% → 48.8% (+11.3 pp) | Extrapyramidal effects vs severe hypoglycemia |
| **Mean (7 core pairs)** | — | **65.9%** | **35.2%** | **57.2% → 65.2% (+8.0 pp)** | **53.8% → 68.1% (+14.3 pp)** | *(Exploratory only; no clinical efficacy claim)* |

*(Across the 7 core pairs, `PocketGullMono-Regular` measures **44.5% → 55.3%** (+10.8 pp). Two diagnostic findings from `scripts/audit_lasa_optical_metrics.py` explain the nuance behind raw sharp IoU:)*
- **Zero-width cancellation & `cap/x` ratio**: `vinBLAStine`/`vinCRIStine` and `chlorproMAZINE`/`chlorproPAMIDE` have **`0.0%`** case-envelope delta because both capitalize identical positions. In `PocketGull-Regular`, lowercase `chlorpromazine`/`chlorpropamide` differ in width by `-10.0 px`, whereas Tall-Man `MAZINE`/`PAMIDE` sum to **`+0.0 px`**, snapping the trailing `E` back into alignment and lowering divergence `46.3% → 38.4%` (`−7.9 pp`). `PocketGull-Regular` also has a higher x-height (`0.536`, `cap/x=1.33`) than `Arial` (`0.519`, `cap/x=1.38`), reducing the vertical step of capitals.
- **Shift-isolated segment & 3 px Gaussian blur**: Across all 10 audited pairs, `PocketGull-Regular` leads `Arial` in **lowercase under 3 px blur** (`46.4%` vs `40.7%`) and closely tracks `Arial` on **Tall-Man segment-only** (`79.8%` vs `80.8%`) and **Tall-Man 3 px blur** (`54.1%` vs `54.8%`). On `vinBLAStine`/`vinCRIStine` (`52.7%` vs `50.1%`) and `buPROPion`/`busPIRone` (`56.0%` vs `51.9%`), `PocketGull-Regular` exceeds `Arial` under blur even where sharp full-word IoU favors width shifts.

### Actionable `v4.x` Design Levers
- Pair Tall-Man casing (`ss03`) with a modest weight/stroke step or UI pill/color contrast rather than relying on horizontal width shifts or raw cap height alone.
- Keep `PocketGullMono` paired with visual cues (diagonal slash in `0`, serifed `I`, curved `l`) since its fixed `38.0 px` cell depresses raw pixel IoU divergence (`0` vs `O`: `31.5%` Mono vs `73.6%` Regular).

### Confusable Character & Bigram Matrix (64 px / 16 px Ink Divergence)
Where proportional glyph geometry shows the clearest measurable separation versus `Arial` is on individual confusable characters and bigrams:

| Confusable Pair | `PocketGull-Regular` (64 px / 16 px) | `PocketGullMono-Regular` (64 px / 16 px) | `Arial` (64 px / 16 px) |
| :--- | :---: | :---: | :---: |
| `I` vs `l` | **66.6% / 73.8%** | 39.5% / 68.8% | 52.7% / 52.7% |
| `rn` vs `m` | **70.9% / 69.8%** | **81.7% / 74.4%** | 37.7% / 23.7% |
| `l` vs `1` | 95.6% / 91.9% | 41.3% / 68.0% | 97.5% / 96.4% |
| `I` vs `1` | 87.5% / 83.8% | 48.5% / 24.0% | 95.3% / 95.0% |
| `0` vs `O` | 73.6% / 66.6% | 31.5% / 49.3% | 73.5% / 75.3% |

*Caveat: Raw pixel IoU does not capture human visual salience — for example, a diagonal slash inside `0` changes relatively few pixels against `O` on a monospace box, yet creates a high-contrast topological cue. Human-factors testing (reaction time, error rate, `n` participants under realistic display luminance) is required before making any clinical safety claim.*

---

## 3. WHO Rural Low-Bandwidth Edge SMoE Benchmarks

### The Telemedicine Bandwidth Barrier
Traditional variable fonts containing universal Unicode coverage often exceed $1.5\text{ MB}$ to $3.0\text{ MB}$, creating catastrophic 20-to-60 second page freeze times on 2G satellite networks in remote field clinics.

### Measured `v4.000` Full-Binary Asset Sizes (On-Disk)
Full theoretical raw transfer estimates (excluding TLS/TCP handshake and HTTP overhead) from `documentation/research/lasa_optical_metrics.json`:

| Asset Cut | Raw TTF Size | Brotli WOFF2 Size | 2G Satellite (64 kbps) | 3G Mobile (384 kbps) |
| :--- | :---: | :---: | :---: | :---: |
| **PocketGullMono-Regular** | 1,145,792 B | **391.7 KB (401,108 B)** | **50.14 s** | **8.36 s** |
| **PocketGull-Regular** | 4,676,736 B | **1,282.6 KB (1,313,384 B)** | **164.17 s** | **27.36 s** |
| **PocketGull-VF** | 19,371,708 B | **7,420.0 KB (7,598,048 B)** | 949.76 s | 158.29 s |

**Subsetting Note**: For 2G/3G first load, deploy regional `unicode-range` WOFF2 subsets rather than any full multi-script binary above, paired with `@font-face` metric overrides (`ascent-override`, `descent-override`, `line-gap-override`) to reduce Cumulative Layout Shift (CLS).

---

## 4. Continuous Validation Scripts

To catch regressions across revisions:
1. **Workstation Daemon** (`scripts/continuous_nih_who_validator.py`):
   - Loads `PocketGull-Regular.ttf`'s real `cmap` table via `fontTools`, checks sampled WHO/sovereign strings for missing glyphs, tracks real `anomalies_detected`, and logs string-level case-envelope deltas with a sleep throttle between batches.
2. **Browser Volunteer Script** (`js/volunteer_worker.js` & `js/volunteer_realtime.js`):
   - Uses idle callbacks (`requestIdleCallback`) for lightweight local checks; client performance and battery impact depend on host device and browser scheduling.

---

## 5. Formal Recommendations for Regulatory Bodies

### For the WHO Digital Health Technical Advisory Group:
1. **Mandate Minimum Unicode Script Coverage for EHR Systems**: Require clinical EHR software procured for humanitarian aid to include complete glyph coverage for regional sovereign and indigenous writing systems to avoid `.notdef` corruption during epidemic alerts.
2. **Adopt SMoE Webfont Chunking**: Endorse 10–20 KB dynamic script sub-setting as the standard for rural mobile health applications.

### For the U.S. FDA (CDRH & CDER) and ISMP:
1. **Enforce Sloan 5:1 Optotype Ratios on Infusion Pump Displays**: Mandate that embedded device displays conform to Louise Sloan 5:1 proportional clearance rather than generic office font metrics.
2. **Codify Continuous Variable Sizing for Narrow Envelopes**: Recognize variable font width interpolation (`wdth: 75%–100%`) as an approved risk mitigation technique to eliminate dangerous text truncation on direct-thermal wristbands and smart pumps.

---

*Verified and sealed under SIL Open Font License 1.1.*  
*PocketGull Project Authors • Portland, Oregon • 2026*
