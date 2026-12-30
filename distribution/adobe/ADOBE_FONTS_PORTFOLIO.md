# PocketGull Superfamily — Adobe Fonts Web Kit Pairing & Foundry Dossier

**Foundry:** PocketGull Typefoundry (`The PocketGull Project Authors` / `PocketGull LLC`)  
**Distribution Posture:** Independently distributed via `https://font.pocketgull.app`, `npm` (`@pocketgull/font`), `jsDelivr`, `WinGet`, `Homebrew`, `SwiftPM`, and direct Stripe Artisan Pro Packs—engineered to pair cleanly alongside **Adobe Fonts (`use.typekit.net`)** Creative Cloud Web Projects.  
**Release Baseline:** `v4.1.0` (`head.fontRevision = 4.0`, `1000 UPM`, Zero-VM OpenType, SIL OFL 1.1 Open-Core + Commercial Artisan Pro Editions)

---

## 1. Bridging Google Design's Selection Rubric & Adobe Fonts Taxonomy

Google Design's *Choosing Web Fonts: A Beginner's Guide* teaches designers to evaluate **7 functional axes**: project scope, brand voice, text length, point-size thresholds (`<= 16pt`, `16-24pt`, `> 24pt`), multi-script coverage, micro-glyph construction (`a`, `g`, numerals), and superfamily/contrast pairing.

When pairing PocketGull with **Adobe Fonts** (`fonts.adobe.com` and `use.typekit.net`), those editorial checks map directly onto Adobe's **structural property filters** and **optical size (`opsz`) subfamilies**:

| Selection Criterion | Google Design Beginner's Guide Rule | Adobe Fonts (`fonts.adobe.com`) Filter / Axis | PocketGull Superfamily Implementation |
| :--- | :--- | :--- | :--- |
| **Project Scope** | Long-term systems require wide weight & style depth | Superfamily / Multi-Classification Pack | 39 SIL OFL open-core cuts + 16-axis `PocketGull-VF` + 5 Artisan COLR/VF Pro Editions |
| **Small Text (`<= 16px`)** | Tall x-height, low contrast, open counters | `x-height: High`, `Contrast: Low`, `opsz: 8..16` (*Caption / Text*) | `PocketGull-Micro` (`<= 12px`) and `PocketGull-Regular` (`13-16px`, Louise Sloan 5:1 apertures) |
| **Medium (`16-24px`)** | Humanist sans or low-contrast slab serif | `Classification: Sans Serif / Slab Serif`, `opsz: 18..24` (*Subhead*) | `PocketGull-Slab-Regular`, `PocketGull-Slab-Bold`, and `PocketGull-VF` (`wght 600`) |
| **Display (`> 24px`)** | Bold sans or expressive display/chromatic cuts | `Classification: Display`, `Weight: Heavy`, `opsz: 36..72` | `PocketGull-Bold`, `Chiseltip`, plus **Botanica v3**, **Kinpaku 24k Gold**, **Secession VF**, **Kumiko VF**, and **Astrolabe VF** |
| **Glyph Anatomy (`a`, `g`, `0-9`)** | Octavio Pardo rule: inspect `a`, `g`, and numerals first | `Double-Story a`, `Single-Loop Open g`, `Lining` & `Tabular Figures` | Double-story `a`, open-loop `g`, plus ISMP `0 / O`, `1 / l / I`, and `2 / Z` disambiguation |
| **Language & Translation** | Eben Sorkin rule: avoid the fallback "ransom note effect" | Web Project Kit Character Set: **All Characters** (not *Default*) | Extended Latin, Cyrillic, Greek, Pan-Tribal stacked diacritics, Syllabics, and 256-cell Braille |
| **Pairing Strategy** | Superfamily similarity or Display + Workhorse contrast | Adobe Font Packs & Cross-Foundry Pairing | Artisan Pro Display (`>24px`) paired with PocketGull Open-Core or Adobe Originals (`<=16px`) |

---

## 2. Artisan Pro Editions (`artisan_foundry.html`) × Adobe Fonts Pairing Recipes

Creative Cloud studios licensing PocketGull's **Artisan Pro Packs** (`$29` single edition / `$49` Complete 5-Edition Suite) can pair each `> 24px` display or COLR/CPAL variable font with either **free PocketGull Open-Core body fonts (`$0`)** or **Adobe Originals** from an active `use.typekit.net` Web Project:

| Artisan Pro Edition (`> 24px` / Drop-Cap) | Free PocketGull Native Anchor (`$0` SIL OFL) | Recommended Adobe Fonts (`use.typekit.net`) Companion | Target Editorial / Product Surface |
| :--- | :--- | :--- | :--- |
| **1. Botanica v3** (`PG-BOTANICA-29`, Herbarium Initials) | `PocketGull Serif VF` (`16px` prose) | **Minion 3** or **Arno Pro** (`font-optical-sizing: auto`) | Botanical monographs, literary essays, apothecary packaging |
| **2. Kinpaku 24k Gold COLR** (`PG-KINPAKU-29`, 4 CPAL palettes) | `PocketGull Regular` (`wght 385` dark-mode IRRD) | **Acumin Variable Concept** (`wght 350..400`) | Luxury galleries, tea houses, restorative hospitality |
| **3. Secession 1897 Tile VF** (`PG-SECESSION-29`, `19.4 KB` WOFF2) | `PocketGull Slab` + `PocketGull Regular` | **Futura PT** or **Neue Haas Grotesk Text** | Museum exhibition catalogs, book jackets & cultural posters |
| **4. Kumiko Shoji Lattice VF** (`PG-KUMIKO-29`, `12.7 KB` WOFF2) | `PocketGull Regular` + `PocketGull Mono` (`600 UPM`) | **Myriad Variable** or **Source Han Sans** | Joinery portfolios, architectural blueprints & tasting menus |
| **5. Astrolabe 3-Color Orrery VF** (`PG-DUO-49` Suite, `16.8 KB` WOFF2) | `PocketGull Serif VF` + `PocketGull Mono` (`600 UPM`) | **Warnock Pro** or **Source Serif 4 Variable** | Planetarium broadsides, ephemeris tables & academic folios |
| **6. Lumen™ Edison & String-Lights** (`PG-DUO-49` Bonus, 9 CPAL + `TNGL` VF) | `PocketGull Regular` + `PocketGull Mono` (`600 UPM`) | **Freight Text Pro** or **Acumin Variable Concept** | Patio bistro menus, indie cinema marquees, weddings & holiday cards |

---

## 3. Open-Core Catalog Property Metadata & Subset Hygiene

| PocketGull Family Member | Classification | Weight (`usWeightClass`) | `x-height` | Stroke Contrast | Recommended Optical Range | Figure Default |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **PocketGull Micro** | Sans Serif (Caption) | `400` | High | Low | `8px - 12px` | Proportional Lining + Slashed `0` |
| **PocketGull Regular / Italic** | Sans Serif (Humanist) | `400` | High | Low | `13px - 20px` | Proportional Lining (`tnum` available) |
| **PocketGull Bold / Bold Italic** | Sans Serif / Display | `700` | High | Low-Medium | `16px - 64px` | Proportional Lining (`tnum` available) |
| **PocketGull Slab (Regular / Bold)** | Slab Serif | `400 / 700` | High | Low | `16px - 36px` | Proportional Lining |
| **PocketGull Serif (Regular / Bold / VF)** | Serif (Transitional) | `400..700` | Medium-High | Medium | `15px - 28px` (>5-paragraph prose) | Proportional Lining & Oldstyle |
| **PocketGull Chiseltip** | Display / Calligraphic | `900` | Medium-High | High | `>= 28px` (Placards & Mastheads) | Display Lining |
| **PocketGull Mono (Regular / Bold / Italic)** | Monospaced (`600 UPM`) | `400 / 700` | High | Low (Uniform) | `11px - 20px` (Tables & Telemetry) | Strictly Tabular (`isFixedPitch = 1`) |

> **Role Discipline & Subset Guard:** Never assign `PocketGull-Fineliner` or `PocketGull-Chiseltip` to standard UI body copy (`13px - 16px`). When pairing with an Adobe Fonts Web Project (`use.typekit.net/<kit-id>.css`), switch **Character Set** from *Default* to **All Characters** so browser auto-translation and Central/Eastern European or Indigenous names never trigger mismatched system fallback glyphs.

---

## 4. Mozilla HTTP Observatory 125+ (Grade A+) CSP & COEP Integration

PocketGull's self-hosted WOFF2 distribution operates with **zero third-party network egress** (`style-src 'self'; font-src 'self';`). When combining PocketGull with an Adobe Fonts CSS Web Project (`https://use.typekit.net/<kit-id>.css`), configure headers as follows to maintain a **125+/100 (Grade A+)** Mozilla Observatory posture:

```http
Cross-Origin-Opener-Policy: same-origin
Cross-Origin-Resource-Policy: same-origin
Cross-Origin-Embedder-Policy: credentialless
Content-Security-Policy:
  default-src 'none';
  script-src 'self';
  style-src 'self' 'unsafe-inline' https://use.typekit.net https://p.typekit.net;
  font-src 'self' https://use.typekit.net data:;
  img-src 'self' https://p.typekit.net data:;
  connect-src 'self';
  frame-ancestors 'self';
  base-uri 'self';
  form-action 'self';
```

- **Zero `'unsafe-inline'` in `script-src`:** Use Adobe Fonts' **CSS `<link>` embed** (`https://use.typekit.net/<kit-id>.css`) rather than legacy inline JS loader snippets so `script-src` remains strictly `'self'`.
- **`COEP: credentialless` Compatibility:** Public cross-origin `use.typekit.net` font responses and `p.typekit.net` stylesheet imports load cleanly under `Cross-Origin-Embedder-Policy: credentialless`.
