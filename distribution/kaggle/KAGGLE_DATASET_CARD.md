# 🕊️ PocketGull Clinical, Mathematical & Telemetry Font Superfamily (`v4.0.1`)

**Canonical Kaggle Dataset Slug**: [`https://www.kaggle.com/datasets/pocketgull/pocketgull-font`](https://www.kaggle.com/datasets/pocketgull/pocketgull-font)  
**Subtitle** *(80 chars max for Kaggle)*:  
`Optotypically calibrated 1000 UPM vector fonts for EHRs, ICU telemetry & STEM`

---

## 1. Kaggle UI Metadata Fields (10.0 Usability Checklist)

### 👤 Authors & Bios

| Author Name | Bio |
| :--- | :--- |
| **The PocketGull Project Authors** | `American graphic designer, computer scientist, and photographer based in the Pacific Northwest; founder of PocketGull Atelier and Lead Architect of the PocketGull Font Superfamily . Engineered PocketGull from physical cardstock felt-marker lettering to unite humanist warmth with Louise Sloan 5:1 optotypes, ISO tactile Braille, and ISMP medication safety standards.` |
| **The PocketGull Project Authors** | `Open-source clinical typography, optometry, and UNDRIP sovereign orthography collective (https://font.pocketgull.app).` |

---

### 🗓️ Temporal & Geospatial Coverage

| Field | Value | Rationale |
| :--- | :--- | :--- |
| **Temporal Coverage Start Date** | `2026-05-01` | Original `v1.0.0` cardstock vector digitization & CERN Zenodo archival release (`10.5281/zenodo.18879500`). |
| **Temporal Coverage End Date** | `2026-12-07` | Current `v4.0.1` production superfamily (OpenType 1.9 `BASE`/`MVAR`/`STAT`, native multi-script shaping, `0 WARN / 0 FAIL` in Rust `fontspector v1.9.0`, `10.5281/zenodo.22309379`). |
| **Geospatial Coverage** | `Global (Pacific Northwest, USA; Pan-Tribal North America; Arctic Inuktitut; Global Clinical & Astronomical Observatories)` | Select **`Global` / `World`** (engineered in **Washington State / Pacific Northwest, USA**; covers 20+ world scripts including Salishan, Osage, Chinuk Pipa, Inuktitut Syllabics, Cherokee, Neo-Tifinagh, Ethiopic Ge'ez, Adlam, and Vai). |

---

### 📜 Provenance, License & DOI

- **License**: **SIL Open Font License 1.1 (`OFL-1.1`)** for all 41 font binaries (`OFL.txt`, zero Reserved Font Name restrictions); **Apache License 2.0** for companion verification/telemetry scripts (`LICENSE-APACHE-2.0.txt`).
- **CERN / Zenodo Permanent DOI**: [`10.5281/zenodo.22309379`](https://doi.org/10.5281/zenodo.22309379)
- **Source Provenance**:
  > Originating from physical cardstock felt-marker lettering drawn by The PocketGull Project Authors at PocketGull Atelier, digitized into 1000 UPM quadratic TrueType (`glyf`) outlines conforming to ISO/IEC 14496-22, ISO 15008 telemetry ergonomics, and Google Fonts / Rust `fontspector v1.9.0` (`0 FAIL` across `39/39` core + `2/2` upcycled cuts). Validated at 100% pass rate against W3C OpenType Sanitizer (OTS), OpenType 2-byte word-boundary alignment (`loca[i] % 2 == 0`), Zero-VM bytecode safety (`0` `fpgm`/`cvt ` bytes), Louise Sloan 5:1 optotype geometry, and Institute for Safe Medication Practices (ISMP) character disambiguation standards.

---

## 2. What's New in `v4.0.1` (Dataset Highlights)

1. **OpenType 1.9 Variable Font Engineering & Multi-Script Shaping**: Added `BASE` v1.0 (12-script baseline coordination), zero-CLS `MVAR` v1.0, `STAT` Format 3 bold linking (`400`→`700`), Apple `meta` (`dlng`/`slng`) tables, ordered `calt`/`zero`→`tnum` tabular slashed-zero composition, `ss01` Spore Trap, `cv11` crossbar `Z`, `usWinDescent=1107` vertical-stack fixes, and merged native Indic/Southeast Asian/Syriac/Adlam shaping into core UI cuts (`0 WARN / 0 FAIL` across all 39 core cuts in Rust `fontspector v1.9.0`, unified `OS/2.achVendID = PKGL`).
2. **Out-of-the-Box `Il1` Disambiguation in Base `cmap` (`PocketGull-Regular` Body Default)**: `PocketGull-Regular` is the canonical 400/500 UI & reading font with a rightward curved clinical foot on base `U+006C` (`l`) and bilateral serifs on base `U+0049` (`I`)—eliminating `1 / l / I` collisions automatically in Matplotlib, R `ggplot2`, and Seaborn without OpenType CSS flags.
3. **Audited TrueType Superfamily + Tabular Data Explorer (`fonts/pocketgull_v4_sfnt_telemetry.csv`)**: Includes all 39 core cuts (`PocketGull`, `Serif`, `Slab`, `Soft`, `Mono`, `Math`, `Chem`, `Lab`, `Genome`, `Algo`, `Music`, `ASL`/`Sign`, `VF`) plus circular-economy upcycled display cuts (**`PocketGull-Botanica.ttf` v3** & **`PocketGull-Kintsugi.ttf` v2** `-45.8%` eco-ink) and the lean `@pocketgull/font` npm package.
4. **16-Axis Variable Font (`PocketGull-VF`) & Z-Layered Anatomical `ASL`/`Sign`**: Live 16-axis `gvar` + `O(1)` `HVAR` tuples and 36 manual alphabet/numeral handshapes (`A–Z`, `0–9`) built via 2D Z-buffered Signed Distance Fields.

---

## 3. Cognitive Science & Game Theory Foundations (4-Level Notebook Walkthrough)

The companion notebook (`pocketgull_kaggle_showcase.ipynb`) uses **Progressive Disclosure** (honoring Nelson Cowan's **4-item working memory limit**) to demonstrate four empirical pillars:
1. **Level 1 — Pre-Attentive Vision (`< 200 ms`) & Separating Equilibrium**: Eliminates `0 / O`, `1 / l / I`, and `2 / Z` collisions (*Spence Signaling*) out of the box in base `cmap` so the reader's eye never makes backward *regressive saccades* (*Karl Friston*).
2. **Level 2 — Defeating Hick's Law & 650nm Scotopic Night Vision**: Reduces the superfamily to **3 core archetypes** (`PocketGullMono-Regular.ttf` for fixed `600 UPM` telemetry/code, `PocketGull-Regular.ttf` for clinical reading/plots, `PocketGull-VF.woff2` for web) and demonstrates a `650nm` rhodopsin-preserving ICU ECG plot.
3. **Level 3 — Bottom-Up Salience Gating (`[!]`)**: Converts invisible *Trojan Source* (`U+202E`) and fake spaces (`U+3164`) into a visible `600 UPM` `[!]` badge (`uni202E.guard`) to prevent silent OS font fallback, while keeping multilingual joiners (`U+200C` / `U+200D`) clean.
4. **Level 4 — Cognitive Offloading & Zero-VM Memory Safety**: Loads `pocketgull_v4_sfnt_telemetry.csv` and live-audits all 41 `.ttf` binaries (`loca[i] % 2 == 0`, `0` `fpgm`/`cvt ` bytecode VM bytes, `head.fontRevision == 4.0`).

---

## 4. Quickstart in a Kaggle Python Notebook (`matplotlib`)

```python
import matplotlib.pyplot as plt
from matplotlib import font_manager

# 1. Register PocketGull v4.0.0 directly from the Kaggle dataset input directory
font_dirs = ["/kaggle/input/pocketgull-font/fonts/ttf"]
for font_file in font_manager.findSystemFonts(fontpaths=font_dirs):
    font_manager.fontManager.addfont(font_file)

# 2. Apply PocketGull for high-acuity, ISMP-disambiguated scientific plots
plt.rcParams["font.family"] = "PocketGull"
plt.rcParams["axes.edgecolor"] = "#334155"
plt.rcParams["axes.linewidth"] = 0.8
```
