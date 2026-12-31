# PocketGull Lumen™ & Christmas Lights — Double-Feature OpenType Suite

**Foundry:** PocketGull Typefoundry (`The PocketGull Project Authors` / `PocketGull LLC`)  
**Live Interactive Specimen & Card Studio:** [https://font.pocketgull.app/christmas-lights/](https://font.pocketgull.app/christmas-lights/)  
**Artisan Foundry & Pro Pairing Studio:** [https://font.pocketgull.app/artisan_foundry.html#font-pairing-studio](https://font.pocketgull.app/artisan_foundry.html#font-pairing-studio)  
**Open-Core License:** [SIL Open Font License 1.1](../OFL.txt) (Zero Reserved Font Names) + Optional Commercial Artisan Suite Patronage (`$49` / `$199`)

---

## 1. Overview & Year-Round Evergreen Architecture

The **Lumen™ Edison Marquee & Holiday String-Lights Double-Feature Suite** combines **6 coordinated OpenType cuts (12 `.ttf` & `.woff2` binaries)** designed for both **year-round hospitality, patio bistros, indie theater marquees, wedding menus, and Baryta letterpress print** (`PocketGull Lumen COLR`) and **winter holiday keepsakes, invitations, and animated web cards** (`Christmas Lights Cursive`, `Color`, `VF`, `Untangled`, and `Tangled`).

Every binary adheres to PocketGull's **Zero-VM OpenType Binary Safety** invariants (`1000 UPM` / `2-byte loca word alignment`, zero `fpgm`/`prep`/`cvt ` bytecode tables, and Brotli Q11 WOFF2 compression).

| # | Font Family | Files (`christmas-lights/fonts/`) | OpenType Architecture | Primary Role |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **PocketGull Lumen COLR** | `PocketGull-Lumen-COLR.ttf` / `.woff2` | `COLR v0` + **9 `CPAL` Palettes** + **`ss01`–`ss16`** | Year-round Warm 2200K Edison marquee, patio bistro menus, Baryta letterpress & holiday display (`>= 28px`) |
| **2** | **Christmas Lights Cursive** | `ChristmasLights-Cursive.ttf` / `.woff2` | `COLRv1` + **4 `CPAL` Palettes** + `calt`, `ss01` | Single-cord continuous script with high-bridge `b/o/v/w` joins and `[word]` Bakelite wall-plug & brass finial ligatures |
| **3** | **Christmas Lights Color** | `ChristmasLights-Color.ttf` / `.woff2` | `COLRv1` + **3 `CPAL` Palettes** | Crisp monoline bulb-strung block capitals (`28 KB` WOFF2) |
| **4** | **Christmas Lights VF** | `ChristmasLights-VF.ttf` / `.woff2` | Variable Font (`TNGL` `0..100`) | Continuous cord-untangling interpolation from crisp taut letters (`0`) to attic knot (`100`) |
| **5** | **Christmas Lights Untangled** | `ChristmasLights-Untangled.ttf` / `.woff2` | Static Monochrome TrueType | Single-color letterpress, foil stamping, laser/plotter cutting & monochrome fallback |
| **6** | **Christmas Lights Tangled** | `ChristmasLights-Tangled.ttf` / `.woff2` | Static Monochrome TrueType | Coiled attic-cord display before untangling (`TNGL = 100` static instance) |

---

## 2. `PocketGull-Lumen-COLR` — 9 Built-In `CPAL` Color Palettes & `ss01`–`ss16`

`PocketGull-Lumen-COLR` uses universally compatible **`COLR v0`** flat color layers so it renders identically across Chrome, Safari, Firefox, Edge, Figma, Adobe Illustrator, InDesign, and Apple Keynote without requiring external SVG or JavaScript.

### Built-In `CPAL` Palettes (`base-palette: 0` through `8`)

| `base-palette` | Palette Name | Lead Swatches (Filament / Cord / Brass / Halo) | Recommended Surface |
| :-: | :--- | :--- | :--- |
| **`0`** *(Default)* | **Warm Tungsten Edison** (`--lumen-edison`) | `#F2EDE0` · `#224E38` · `#D0A452` · `#FFB444` | Dark obsidian (`#0B1220` / `#151412`), patio bistro & cinema marquee |
| **`1`** | **Classic Holiday Multi** | `#F5F0E2` · `#22523A` · `#D6AC58` · `#E43A38` · `#2AAE60` | Festive winter banners & holiday cards on dark slate |
| **`2`** | **Nordic Frost & Seafoam** | `#EEF4FA` · `#285852` · `#B8C6D6` · `#7CCCFF` · `#5CE0BA` | Winter solstice posters & cool midnight interfaces |
| **`3`** | **Baryta Letterpress Ink** (`--lumen-letterpress`) | `#183026` · `#264E3A` · `#B2863A` *(zero halo bleed)* | Warm parchment, cotton rag paper (`#F6F2EB`) & printed menus |
| **`4`** | **Midnight Navy & Burnished Brass** | `#F4EEE0` · `#263854` · `#DAB256` · `#ECC05C` | Jazz clubs, evening event programs & theater bills |
| **`5`** | **Crimson Velvet Theatre** | `#ECE0C6` · `#94262A` · `#D6B05E` · `#FFD270` | Indie cinema marquees, gala invitations & stage posters |
| **`6`** | **Evergreen Pine & Gold** | `#F4ECD6` · `#285C42` · `#DAB258` · `#BC282C` | Botanical conservatories, lodge signage & seasonal menus |
| **`7`** | **Terracotta Patio & Teal** | `#F4E6D0` · `#B0743E` · `#E0A848` · `#2EAEAC` | Courtyard cafés, craft breweries & summer festival posters |
| **`8`** | **Champagne Wedding & Rose** | `#F8F3E8` · `#94763E` · `#DEB860` · `#F2A8A2` | Wedding invitations, reception table cards & celebratory menus |

### Stylistic Sets (`ss01`–`ss16`)

| Feature Tag | Architecture & Visual Treatment | CSS Activation |
| :---: | :--- | :--- |
| *Default* | Clean monoline bulb-strung marquee letterforms with brass sockets & warm filament halos | `font-feature-settings: normal;` |
| **`ss01`** | **Ribbon Strand** — Flowing decorative ribbon woven behind each bulb character (`11` COLR layers) | `font-feature-settings: "ss01" 1;` |
| **`ss02`** | **3D Perspective Tunnel** — Extruded dimensional marquee depth (`7` COLR layers) | `font-feature-settings: "ss02" 1;` |
| **`ss03`** | **Attic Coil** — Vintage looped cord wrapping around letter stems (`14` COLR layers) | `font-feature-settings: "ss03" 1;` |
| **`ss04`** | **Architectural Roofline** — Eave-hung garland drape along top serifs & crossbars (`11` COLR layers) | `font-feature-settings: "ss04" 1;` |
| **`ss05`** | **3D Volumetric Bulbs** — Faceted glass C7/Edison bulb geometry (`18` COLR layers) | `font-feature-settings: "ss05" 1;` |
| **`ss06`** | **Tinsel Garland** — Festive evergreen/tinsel texture along strokes (`12` COLR layers) | `font-feature-settings: "ss06" 1;` |
| **`ss07`** | **Marquee Signboard & Bracket Finials** — Framed signboard tiles with `\|[` and `]\|` end-cap ligatures | `font-feature-settings: "ss07" 1;` |
| **`ss08`–`ss09`** | **Contextual Chained Garland I & II** — Context-aware entry/medial/terminal cord joins across words | `font-feature-settings: "ss08" 1;` |
| **`ss10`, `ss13`** | **Compact Low-Layer Cuts** — Streamlined 6-layer (`ss10`) and 4-layer (`ss13`) cuts for smaller sizes (`20–28px`) | `font-feature-settings: "ss10" 1;` |
| **`ss11`–`ss12`, `ss14`–`ss16`** | **Extended Bistro Banner & Festoon Alternates** — 3-pass contextual chaining alternates for multi-word banners | `font-feature-settings: "ss11" 1;` |

---

## 3. `ChristmasLights-Cursive` (`COLRv1`) — Continuous Cord, `[plug]` Finials & 4 Palettes

`ChristmasLights-Cursive` threads an unbroken electrical cord through connected script letterforms:

- **Contextual High-Bridge Joins (`calt`, enabled by default):** Letters following high-exit characters (`b`, `o`, `v`, `w`) automatically substitute high-entry bridge glyphs so the cord never breaks or collides.
- **Bakelite 2-Prong Wall Plug & Brass End-Finial (`[word]`):** Wrap any word or phrase in square brackets—e.g. `[merry]`, `[bistro]`, or `[gingerbread]`—to render a vintage 2-prong Bakelite electrical plug on the leading cord and a turned brass terminal finial on the trailing end.
- **ALL-CAPS to Connected Lowercase (`ss01`):** Enabling `"ss01" 1` maps uppercase keyboard input directly onto continuous connected lowercase cord glyphs.
- **4 Built-In `CPAL` Palettes:**
  - `base-palette: 0` (`--cl-cursive-hearth`) — **Terracotta Hearth** (`#264B37` pine cord + warm terracotta, amber & sage bulbs)
  - `base-palette: 1` (`--cl-cursive-print`) — **Baryta Print** (`#1B4332` deep forest cord + high-contrast letterpress bulbs for light paper)
  - `base-palette: 2` (`--cl-cursive-gingerbread`) — **Gingerbread & Royal Icing** (`#DFD3C1` icing cord + spiced terracotta, gold & sage bulbs on `#211712`)
  - `base-palette: 3` (`--cl-cursive-multi`) — **Vintage 1950s Multi** (`#225A35` cord + `#FFB347` amber, `#FF5C66` ruby, `#3FB950` emerald & `#58A6FF` cobalt C7 bulbs)

---

## 4. `ChristmasLights-VF` (`TNGL` Axis) & Observatory 125+ CSS Recipes

All styles load as pure static stylesheets and WOFF2 binaries with **zero `'unsafe-inline'` scripts**, maintaining a **125+/100 (Grade A+)** Mozilla HTTP Observatory posture:

```css
/* 1. Year-Round Lumen Edison Marquee (Dark) & Baryta Letterpress (Light Paper) */
@font-face {
  font-family: "PocketGull Lumen COLR";
  src: url("/christmas-lights/fonts/PocketGull-Lumen-COLR.woff2") format("woff2");
  font-weight: 400 700;
  font-display: swap;
}

@font-palette-values --lumen-edison {
  font-family: "PocketGull Lumen COLR";
  base-palette: 0; /* 0 = Warm Tungsten Edison, 3 = Baryta Letterpress, 8 = Champagne Wedding */
}

.bistro-marquee {
  font-family: "PocketGull Lumen COLR", "PocketGull Bold", sans-serif;
  font-palette: --lumen-edison;
  font-size: clamp(2rem, 5vw, 3.75rem);
}

/* 2. Connected Single-Cord Cursive with [Bakelite Plug] Ligatures */
@font-face {
  font-family: "Christmas Lights Cursive";
  src: url("/christmas-lights/fonts/ChristmasLights-Cursive.woff2") format("woff2");
  font-display: swap;
}

@font-palette-values --cl-cursive-gingerbread {
  font-family: "Christmas Lights Cursive";
  base-palette: 2;
}

.string-lights-script {
  font-family: "Christmas Lights Cursive", cursive;
  font-palette: --cl-cursive-gingerbread;
  font-feature-settings: "calt" 1;
}

/* 3. Variable Cord Untangling Axis (TNGL: 0 = Taut & Crisp, 100 = Tangled Attic Knot) */
@font-face {
  font-family: "Christmas Lights VF";
  src: url("/christmas-lights/fonts/ChristmasLights-VF.woff2") format("woff2");
  font-display: swap;
}

.untangling-title {
  font-family: "Christmas Lights VF", sans-serif;
  font-variation-settings: "TNGL" 0;
  transition: font-variation-settings 0.6s cubic-bezier(0.22, 1, 0.36, 1);
}
```

### Recommended Body & Tabular Pairings (`<= 16px`)
- **PocketGull Native (`$0` SIL OFL 1.1):** Pair `PocketGull Lumen COLR` or `Christmas Lights Cursive` (`>= 28px`) with `PocketGull Regular` (`font-weight: 385` on dark OLED substrates for Helmholtz irradiation compensation, `400` on Baryta paper) and `PocketGull Mono` (`600 UPM` fixed pitch) for prices, seating times, and ticket numbers.
- **Adobe Fonts (`use.typekit.net`):** Pairs cleanly with **Freight Text Pro** or **Acumin Variable Concept** (set Web Project Kit Character Set to **All Characters**; see [ADOBE_FONTS_PORTFOLIO.md](../distribution/adobe/ADOBE_FONTS_PORTFOLIO.md)).
- **Google Fonts:** Pairs cleanly with **Lora** or **Plus Jakarta Sans**.

---

## 5. Licensing & Foundry Patronage

- **SIL Open Font License 1.1 ([OFL.txt](../OFL.txt)):** All 12 font binaries in `christmas-lights/fonts/` and `ChristmasLights-Font-Complete.zip` are freely usable, modifiable, and redistributable (including in personal, open-source, and commercial works) under the terms of **SIL OFL 1.1** with **Zero Reserved Font Names**.
- **Commercial Artisan Foundry Suite & Patronage ([artisan_foundry.html](../artisan_foundry.html#pro-packs)):**
  - **Complete Kinetic Suite + Lumen Bonus (`$49` USD one-time, `PG-DUO-49`):** Bundles commercial studio EULA coverage for **Botanica™ v3**, **Kinpaku™ 24k Gold COLR**, **Secession™ 1897 Tile VF**, **Kumiko™ Shoji Lattice VF**, and **Astrolabe™ 3-Color Orrery VF** alongside the complete **Lumen™ & String-Lights Suite** (10 workstations & 10 apps).
  - **Unlimited Agency License (`$199` USD one-time, `PG-AGENCY-199`):** Adds unlimited workstations, web/app/broadcast embedding, and a written Legal IP Warranty & Indemnification Certificate from **PocketGull LLC**.
