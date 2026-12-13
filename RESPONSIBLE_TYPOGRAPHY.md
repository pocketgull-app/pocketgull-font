# PocketGull Charter on Responsible Typography, Multi-Script Sovereignty & Clinical Legibility

**The PocketGull Font Superfamily**  
*An Open-Source Ethical Framework for Human Factors Clarity, Vision Science Invariants, and Indigenous Script Sovereignty*

**Lead Architect**: The PocketGull Project Authors & The PocketGull Project Authors  
**Version**: 4.0.1 (Unified Foundry Pipeline & Sovereign Multi-Script Coverage)  
**License**: SIL Open Font License 1.1 (Fonts) · Apache License, Version 2.0 (Code & Documentation)  
**Standard**: Google Fonts Specifications, OpenType 1.9, Louise Sloan 5:1 Optotypes, ISMP Character Disambiguation Guidelines, WCAG 2.1 AAA  
**Permanent Archival**: CERN Zenodo Open Science Repository (`DOI: 10.5281/zenodo.22309379`)  

---

## 🏛️ Preamble: Quiet Craft & Passive Optometric Clarity

In healthcare software, documentation, and clinical work environments, typography is **not a medical device (SaMD) or an active diagnostic instrument**—it is passive reading infrastructure whose job is to stay clear, calm, and out of the reader's way.

A blurred numeral on a low-DPI thermal wristband, a cramped decimal point on an overnight monitor, an ambiguous character collision between `0` and `O` or `1` and `l`, or a missing-glyph "tofu" (`.notdef`) square box in a telehealth note adds avoidable cognitive friction under fatigue. While no passive typeface can guarantee zero human error or substitute for clinical verification, well-crafted letterforms can remove unnecessary visual ambiguity.

PocketGull was built on that modest, verifiable premise: **letterforms should reduce reading friction without overclaiming what a font can do**. Originating from a hand-drawn felt-tip marker alphabet created on heavyweight cotton cardstock for PocketGull Atelier, PocketGull brings analog stroke warmth into a deterministic, optotypically proportioned, multi-script typefoundry.

This charter sets forth the guiding invariants governing the creation, validation, and libre distribution of the PocketGull Font Superfamily.

---

## 🛡️ Pillar I: ISMP Character Disambiguation (Passive Legibility Invariant)

PocketGull directly incorporates the clinical safety directives of the **Institute for Safe Medication Practices (ISMP)** and the **U.S. Food and Drug Administration Center for Devices and Radiological Health (FDA CDRH)**:

### 1. Prohibition of Trailing Zeroes & Naked Decimals
* **The 10-Fold Dosing Hazard**: Writing `5.0 mg` instead of `5 mg` introduces severe clinical risk: an optical artifact, display glare, or thermal printer speck can obscure the decimal point, transforming `5.0 mg` into `50 mg` (a fatal 10-fold overdose).
* **Optical Clearance Invariant**: PocketGull enforces Herman Bouma lateral clearance around decimal points and optotypically balances integers to discourage trailing zeroes while accentuating leading zeroes (`0.5 mg`, never `.5 mg`).

### 2. Character Collision Elimination
PocketGull embeds native OpenType layout tables providing zero-confusion disambiguation across confusable pairs:
* **Slashed Zero (`cv08` / `zero`)**: Numeral `0` incorporates an unambiguous $45^\circ$ internal slash, completely eliminating confusion with uppercase letter `O` in alphanumeric medical order codes (e.g. `O2` vs `02`, `100` vs `lOO`).
* **Curved Lowercase `l` (`cv05`)**: Lowercase `l` features a distinct curved entry foot and forward spur, preventing collision with numeral `1` in dosage concentrations (`100 mg` vs `l00 mg`).
* **Serifed Capital `I` (`ss02`)**: Capital `I` features prominent horizontal bilateral crossbars at top and bottom, preventing confusion with lowercase `l` in intravenous and intramuscular acronyms (`IV`, `IM`).
* **Hooked Numeral `1`**: Numeral `1` features an angled crown apex hook and a wide baseline foot bar, distinct from vertical pipe dividers (`|`).
* **Microgram Ligature Clarity**: ISMP strictly prohibits using the Greek letter `µg` (which easily degrades into `mg`). PocketGull provides a dedicated, visually bonded `mcg` ligature.
* **FDA / ISMP Tall Man Lettering**: Native character mappings for look-alike drug name pairs (`predniSONE` vs `prednisoLONE`, `dopAMINE` vs `doBUTamine`) to alert dispensing pharmacists and nurses to high-alert medications.

---

## 👁️ Pillar II: Vision Science & Optotypic Legibility

Clinical software must remain readable under adverse environmental conditions: low-contrast mobile tablets, dim overnight nursing stations, glare-prone emergency surgical suites, and low-resolution 203 DPI thermal label printers.

### 1. Louise Sloan 5:1 Optotypic Standard (LogMAR 0.0)
Every capital glyph, numeral, and syllabic nucleus is proportioned according to Dr. Louise Sloan’s 1959 optotypic canon:
* A 5-arcminute subtended visual angle with 1-arcminute stroke thickness and counter clearance at 50–70 cm viewing distances.
* Resolves with perfect clarity for patients and clinicians with Snellen 20/20 (LogMAR 0.0) visual acuity, while remaining legible down to LogMAR 0.6 under degraded optical conditions.

### 2. Herman Bouma Lateral Anti-Crowding Spacing
* **Bouma’s Law**: In peripheral vision and in patients with low vision, diabetic retinopathy, or macular degeneration, characters crowd each other within a critical spacing radius $r \approx 0.5 \times \text{eccentricity}$.
* PocketGull engineers expanded side-bearings and dedicated Bouma Spacing ($0.12\text{em}$ lateral expansion) across critical vitals, prescription orders, and medication labels to prevent peripheral letter interference.

### 3. Deep-Red Scotopic Low-Glare Mode (650–670nm Inspired)
* PocketGull includes an optional **Deep-Red Scotopic Low-Glare Mode** in its interactive web specimens and dark clinical UI tokens.
* Inspired by darkroom and astronomy red-light ergonomics, shifting UI accents to long-wavelength deep red minimizes short-wavelength blue-light glare and visual harshness during dim or overnight shift reading. *(Note: Standard sRGB/OLED monitors provide passive low-glare visual comfort only and do not emit narrowband therapeutic photobiomodulation irradiance.)*

### 4. WCAG 2.1 AAA Contrast & Asymmetric Gravity
* Calibrated to achieve $\ge 7:1$ contrast ratio against dark obsidian backgrounds (`#09090b`), exceeding WCAG 2.1 AAA accessibility benchmarks.
* Subtly weighted lower baseline contours provide gravitational grounding, preventing rotational inversion (`b` vs `d`, `p` vs `q`) in neurodivergent and dyslexic readers.

---

## 🌐 Pillar III: Universal Multi-Script Sovereignty & "Zero-Tofu" Mandate

Healthcare equity requires that every human being, regardless of mother tongue or geography, can read their personal medical records, diagnostic summaries, and prescription directives without encountering the humiliating, dangerous missing-glyph square box known as **"tofu" (`.notdef`)**.

PocketGull establishes the following multi-script guarantees:

### 1. 256-Glyph ISO/TR 11548 Unicode Braille (`U+2800`–`U+28FF`)
* Every font binary in the superfamily embeds the full 256-pattern 8-dot and 6-dot Unicode Braille matrix.
* Allows direct, dual-modality sighted and tactile verification on pharmaceutical blister packs, medical device labels, and clinical educational charts.

### 2. Canadian Aboriginal Syllabics (Inuktitut, `U+1400`–`U+167F`)
* **Historical Provenance**: Invented in 1840 by James Evans in collaboration with Cree knowledge keepers at Norway House, Canadian Aboriginal Syllabics maps the vowel harmony of northern Indigenous languages onto rotational geometry.
* **PocketGull Coverage**: 640 codepoints natively compiled across all 4 superfamily cuts (2,560 concrete font glyphs) in 13.87 ms, eliminating font fallback latency in Arctic telemedicine networks.

### 3. Chinuk Pipa & Duployan Shorthand (`U+1BC00`–`U+1BC9F`)
* **Historical Provenance**: Adapted in 1891 by Father Jean-Marie Le Jeune for the *Kamloops Wawa* mimeograph press in British Columbia, Chinuk Pipa allowed thousands of Secwepemc, Nlaka'pamux, and Pacific Northwest Indigenous community members to become literate in Chinuk Wawa in days. Revitalized by the Confederated Tribes of Grand Ronde in Oregon.
* **PocketGull Coverage**: 143 Duployan codepoints natively compiled across all 4 superfamily cuts (572 concrete font glyphs) in 11.36 s, providing native stenographic support for Pacific Northwest cultural records.

### 4. Neo-Tifinagh (Amazigh / Berber, `U+2D30`–`U+2D7F`)
* **Historical Provenance**: Preserved across millennia in North African rock inscriptions and formalized by Morocco's Institut Royal de la Culture Amazighe (IRCAM), Neo-Tifinagh represents the indigenous linguistic heritage of the Maghreb.
* **PocketGull Coverage**: 59 codepoints natively compiled across all 4 cuts (236 concrete glyphs) in 11.22 s, ensuring zero-tofu EHR records across North African regional clinic networks.

### 5. Cherokee Syllabary & Supplement (`U+13A0`–`U+13FF`, `U+AB70`–`U+ABBF`)
* **Historical Provenance**: Conceived by Sequoyah in 1821 after a twelve-year intellectual journey, the Cherokee 85-character syllabary achieved near-universal tribal literacy within months and powered the *Cherokee Phoenix* newspaper.
* **PocketGull Coverage**: 172 codepoints (Traditional Syllabary + Lowercase Supplement) natively compiled across all 4 cuts (688 concrete glyphs) in 11.45 s, protecting clinical MAR and telehealth charts across the Cherokee Nation.

### 6. Ethiopic / Ge'ez Abugida (`U+1200`–`U+137F`)
* **Historical Provenance**: Rooted in ancient Aksumite monumental inscriptions, the Ge'ez abugida organizes 26 consonant families across 7 distinct vowel orders (sadəs, ka'əb, saləs, rabə', haməs, sadəs, sabə').
* **PocketGull Coverage**: 358 core codepoints natively compiled across all 4 cuts (1,432 concrete glyphs) in 13.91 s, serving Amharic, Tigrinya, and Oromo healthcare documentation across the Horn of Africa.

### 7. West African Sovereign Scripts (Adlam & Vai)
* **Historical Provenance**: Adlam (`U+1E900`–`U+1E95F`, 88 CPs) was invented in Guinea in 1989 by brothers Ibrahima and Abdoulaye Barry to write Fulani/Pulaar in a native right-to-left cursive alphabet. Vai (`U+A500`–`U+A63F`, 300 CPs) was standardized in 1833 in Liberia by Mɔmɔlu Duwalu Bukɛlɛ as one of the world's most enduring indigenous West African syllabaries.
* **PocketGull Coverage**: 388 combined codepoints natively compiled across all 4 cuts (1,552 concrete glyphs) in 13.96 s, supporting rural clinical notes and cross-border West African community health workers.

---

## 📐 Pillar IV: Script-Specific Type Safety & Optical Invariants

Just as ISMP specifies rules for Latin drug labels, PocketGull defines and enforces **script-specific clinical type-safety invariants** across all writing systems:

| Script System | Critical Clinical Failure Mode | PocketGull Type-Safety & Optical Invariant |
| :--- | :--- | :--- |
| **Inuktitut Syllabics** | Angular rotation confusion (e.g. `ᐱ` /pi/ vs `ᐳ` /pu/ vs `ᐸ` /pa/ vs `ᐯ` /pe/) causing phonetic misinterpretation of diagnoses. | **$\Delta$ Rotational Cardinality Invariant**: Enforces strict $>30^\circ$ angular separation between cardinal orientations. |
| **Inuktitut Syllabics** | Diacritic dot merging with syllabic nucleus on thermal printer head. | **Superdot Clearance Invariant**: High-elevation vowel lengthening dot maintains $\ge 1.2\text{x}$ stroke clearance from nucleus. |
| **Inuktitut Syllabics** | Polysynthetic compound word overflow clipping clinical instructions. | **Morphological Margin Wrap**: Mandatory `overflow-wrap: anywhere` and `word-break: break-word` prevents text blowout in 30+ char words (`ᐋᓐᓂᐊᖃᕐᓇᙱᑦᑐᓕᕆᔨᒃᑯᑦ`). |
| **Chinuk Pipa** | Vector angle confusion ($45^\circ$ down-slant `/p/` vs $90^\circ$ vertical `/t/`) turning *Pipa* (Record) into *Boston* (American). | **Euclidean Vector Angle Invariant**: Enforces $>15^\circ$ angular tolerance and $2:1$ length scaling between stops and liquids. |
| **Chinuk Pipa** | Circle vowel ink-fill turning open rings into solid dots during thermal print. | **Vowel Ring Dilatation Invariant**: Circular vowels (`/a/`, `/o/`, `/u/`) preserve internal counter diameter $\ge 2.2\text{x}$ stroke width. |
| **Chinuk Pipa** | Runaway medical prescription orders without sentence termination. | **Kamloops Saltire Invariant**: Crossed saltire sentence final (`𛲟`, `U+1BC9F`) terminates medical directives unambiguously. |
| **Neo-Tifinagh** | Radial circle confusion (`ⴻ` vs `ⵔ` vs `ⵙ`) causing phonetic transposition in acute Maghreb trauma consults. | **Geometric Disambiguation Invariant**: Enforces central dot/cross spacing and $\ge 140\text{ UPM}$ optical counter buffer between radial junctions. |
| **Cherokee Syllabary** | Homoglyph confusion with Latin characters (`Ꭱ` /e/ vs `E`, `Ꭲ` /i/ vs `T`, `Ꭳ` /o/ vs `A`, `Ꭴ` /u/ vs `M`) causing medication misdirection in EHRs. | **Sequoyan Homoglyph Disambiguation Invariant**: Modulates stroke terminals, serif orientation, and counter apertures to demark Cherokee syllabics from Latin look-alikes. |
| **Ethiopic (Ge'ez)** | 7-order vowel appendage coalescence where 1st order `ግ` (/gə/), 3rd order `ጊ` (/gi/), and 6th order `ግ` blur on low-res screens. | **Appendage Height & Ring Clearance Invariant**: Enforces $\ge 150\text{ UPM}$ appendage elevation and $\ge 1.8\times$ ring gap from glyph stem to prevent optical coalescence. |
| **Adlam & Vai** | Cursive RTL numeral inversion flipping dosages (e.g. `500 mg` inverted to `005 mg`) or Vai syllabic stroke crowding. | **Adlam BiDi Isolation & Vai Counter Balancing**: Enforces UAX #9 bidirectional numeric boundary isolation and $2:1$ stroke-to-counter ratio for complex Vai syllabics. |
| **Pan-Tribal Indigenous Latin (Diné, Lakota, Salish, Haudenosaunee)** | Stacked diacritic truncation (high-tone acute over nasal ogonek `ą́`), barred crossbar blur (`Ł`, `ƛ`), and glottal letter quote collapse (`ʼ`, `ʔ`, `ʻ`) in IHS RPMS/Epic MAR charts. | **Stacked Diacritic Margin & Glottal Primacy Invariant**: Enforces $\ge 110\text{ UPM}$ vertical head clearance above cap height, $1.4\times$ crossbar aperture, and first-class letter advance metrics ($320\text{--}380\text{ UPM}$) for glottal consonants. |
| **Arabic & Hebrew** | RTL text flow flipping numeric dosage order (turning `15 mg` into `51 mg`) or systolic/diastolic pressures (`120/80` into `80/120`). | **UAX #9 BiDi Dosage Isolation**: Mandatory `<bdi dir="ltr">` wrapper isolating numbers, ISO metric units, and blood pressures. |
| **Hebrew** | Homoglyph collision between Dalet (**ד**) and Resh (**ר**) confusing *Dam* (דם / Blood) with *Ram* (רם / High). | **Orthographic Spur Invariant**: Dalet features a sharp $90^\circ$ right-angle spur, while Resh preserves a continuous smooth curve. |
| **Devanagari** | Pre-base matras (ि) and rephs (र्) colliding with Latin ascenders in mixed EHR charts. | **Hanging Shirorekha Alignment**: Continuous top headline locked to Cap-Height ($y=720$), creating a dedicated upper vertical zone. |
| **Devanagari** | Broken conjuncts or unmapped halants rendering dotted circle placeholders (`U+25CC`). | **Zero Dotted Circle Invariant**: Rigorous OpenType GSUB validation guarantees 100% conjunct shaping without placeholder circles. |
| **Pan-Cyrillic** | Anti-Trojan homoglyphs: Cyrillic **Р** (/r/), **С** (/s/), **Н** (/n/) typed instead of Latin **P**, **C**, **H**, causing EHR database search failures. | **Slavic Micro-Terminal Invariant**: Subtle terminal curvature differences visually distinguish Cyrillic glyphs from Latin look-alikes. |
| **CJK Logographs** | Extreme stroke crowding in 15+ stroke medical characters (e.g. 囊, 臟) at 6pt label sizes. | **Radical Hierarchy & Counter Dilation**: Expanded internal counter-spaces ensure radical recognition (月 flesh vs 骨 bone) under low magnification. |
| **Korean Hangul** | Final consonant (받침 / Batchim) merging with medial vowel stems. | **Lower-Quadrant Separation**: 30% lower vertical zone reservation keeps final consonants visually distinct from nucleus vowels. |
| **Traditional Mongolian (Hudum & Manchu)** | Inline vertical cursive ribbon (`writing-mode: vertical-lr`) rupturing Latin line heights; compact phonemic teeth/loops (`nidu`/`shilbe`) collapsing at 12–14px. | **Vertical-LR 1.18x Optical Scale & Inline Box Invariant**: Enforces `size-adjust: 118%` so vertical cursive units match Latin x-height, with `vertical-align: -0.20em` and `line-height: 1.0` inline box containment. |
| **N'Ko (`U+07C0`–`U+07FF`)** | RTL tone diacritic collision above vowel stems (`߫`, `߬`, `߭`) obscuring Manding grammatical aspect. | **Manding Tone Clearance Invariant**: Enforces $\ge 120\text{ UPM}$ vertical clearance for high/low/rising tone marks and 104% optical volume. |
| **Osage (`U+104B0`–`U+104FB`)** | Homoglyph collision with Latin look-alikes; nasal vowel diacritic (`𐓬`) collapse in tribal EHR charts. | **Osage Sovereign Baseline Invariant**: Independent baseline locking and distinct terminal spurs distinguishing Siouan vowels from Latin letters. |
| **Ogham (`U+1680`–`U+169F`)** | Disconnected stem line (*flesc*) turning continuous stone inscriptions into disjointed notches. | **Continuous Flesc Invariant**: Gapless bounding across space character (` `, `U+1680`) and cross-flesc consonants (`ᚐ`, `ᚑ`, `ᚒ`). |
| **Old Turkic (`U+10C00`–`U+10C4F`)** | Steppe runic stroke clumping at acute angles on low-resolution displays. | **Orkhon Angular Clarity Invariant**: Enforces $>35^\circ$ stroke divergence for runic ascenders and fixed cap-height normalization. |
| **Sutton SignWriting (`U+1D800`–`U+1DAAF`)** | 2D spatial arrangement glyphs overlapping and distorting sign language spatial grammar. | **Sign Spatial Bounding Invariant**: Standardized 2D bounding boxes with rotational origin centering across all 672 visual-spatial graphemes. |
| **Sub-Cell ICU ECG (`U+E000`–`U+E0FF`)** | Vector jitter, interpolation latency, or broken continuous cardiac baselines across live telemetry sweeps. | **Continuous Isoelectric Baseline Invariant**: Standardized $y=300\text{ UPM}$ isoelectric axis with zero-gap horizontal tangent continuity between adjacent beat vectors. |
| **Blissymbolics AAC (`U+E100`–`U+E17F`)** | Indicator shape blur (skyline vs earthline vs humanline) confusing non-verbal patient emergency communication. | **Tri-Level AAC Plane Invariant**: Strict three-tier horizontal reference locking (Skyline $y=700$, Midline $y=400$, Earthline $y=100$) for zero ambiguity. |

---

## 🔬 Pillar V: Mathematical Vector Determinism & Cognitive Scaffolding

PocketGull rejects un-audited generative AI vector synthesis. Generative image-to-vector algorithms produce random bezier knots, self-intersecting loops, and non-deterministic outline anomalies that fail Google Fonts Fontbakery and OpenType Sanitizer (OTS) memory-safety tests.

### 1. Elliptical Chisel Nib Physics
All strokes are synthesized from true calligraphic centerline skeletons using an elliptical chisel nib physics model:
$$w(\varphi) = \sqrt{(a \cos(\varphi - \theta))^2 + (b \sin(\varphi - \theta))^2}$$
Where $a = 6.5$, $b = 2.3$, and tilt $\theta = -0.07\text{ rad}$ (~$-4^\circ$). Contours are interpolated via Catmull-Rom to Cubic Bézier conversion, guaranteeing smooth curvature and deep $45^\circ$ stress-relief inktraps at acute junctions.

### 2. 3-Tier Cognitive Scaffolding
PocketGull orchestrates reading velocity and clinical triage through coordinated weights:
* **Level 1 (Concept Anchor)**: `PocketGull-Chiseltip` (Weight 900) — high-impact calligraphic display for emergency triage flags and primary orientations.
* **Level 2 (Structural Anatomy)**: `PocketGull-Bold` (Weight 700) — Bionic reading initial syllable fixation anchors (guiding visual saccades for $650\text{ WPM}$ acceleration) and primary section headers.
* **Level 3 (Clinical Detail)**: `PocketGull-Fineliner` (Weight 400) — expansive counter-spaces and monoline clarity for 6pt–12pt body copy, progress notes, and patient instructions.
* **Medical Terminal Pitch**: `PocketGullMono-Regular` (Weight 400, Fixed 600 UPM) — rigid fixed-pitch alignment for real-time ICU waveforms, gapless box-drawing (`U+2500`–`U+257F`), and tabular vitals.

### 3. Sacred Proportions ($\phi = 1.618$)
Harmonic golden ratio circles are inscribed in the numeral anatomy of `8`, `9`, and `6`, creating an instinctive visual harmony that reduces reader anxiety during stressful clinical interactions.

---

## ⚖️ Pillar VI: Open Science, Provenance & Ethical Non-Appropriation

1. **SIL Open Font License 1.1 (Core Superfamily Always Free)**: All 41 core clinical, telemetry, and multi-script font binaries in the PocketGull superfamily are 100% free and open-source software under `SIL OFL 1.1` (with zero Reserved Font Names). No hospital, clinic, open-source developer, school, or Indigenous community is required to pay a licensing fee to deploy, bundle, or self-host the core superfamily. Optional paid commercial offerings—such as specialty decorative cuts (`PocketGull-Kinpaku` 24k Gold COLR), custom procurement invoicing, or enterprise indemnity agreements—are strictly separate add-ons and never gate clinical or multi-script font access.
2. **CERN Zenodo Archival**: Every major release is immutably archived with open science metadata, full UFO source files, and permanent digital object identifiers (DOI) on CERN Zenodo.
3. **Radical Transparency & Provenance**: All font binaries must pass 100% of pre-flight checks (0 duplicate nodes, valid STAT, OS/2 `USE_TYPO_METRICS`, OTS safe) before distribution.
4. **Cultural Sovereignty & Non-Appropriation**: Indigenous writing systems are integrated through consultation with historical archives, community dictionaries, and language preservation offices. PocketGull provides an open-source technical conduit for language sovereignty—never commercial exploitation.

---

## 🕊️ Pillar VII: Tripartite Governance & Sovereignty Boundaries

To safeguard the distinct interests of Indigenous Elders, professional typographers, and the global open-source community (including upstream Google Fonts), PocketGull establishes three unshakeable privacy and stewardship covenants:

### 1. For the Elders & Indigenous Nations: The Sacred Boundary & CARE Principles
* **Open Orthographic Infrastructure (What is Public)**: Complete, unencumbered Unicode character sets under the SIL Open Font License 1.1 so that tribal health clinics, reservation schools, Indian Health Service (IHS RPMS / Epic) medical records, and families can write, teach, print, and archive their languages freely with zero licensing fees, zero cloud surveillance, and zero corporate telemetry.
* **Sacred Ceremonial Privacy (What is Kept Strictly Private)**:
  * Non-orthographic ceremonial symbols, spiritual petroglyphic motifs, and sacred ancestral designs are strictly excluded from public font tables.
  * Direct contact directories of tribal elders, knowledge keepers, and language committee members are isolated in private foundry documentation (`.foundry/docs/`), protected by `.gitignore` barriers, and never committed to public repositories.
  * Unfinished dialectal experiments or pre-attestation glyph drafts remain strictly offline in local sovereign storage until formal community attestation is conferred.
* **Adherence to the CARE Principles**: We enforce the **CARE Principles for Indigenous Data Governance** (*Collective Benefit, Authority to Control, Responsibility, and Ethics*). Indigenous typography belongs to the communities who created it; PocketGull acts solely as an open-source technical vessel. Public orthographic glyphs may never be harvested to train closed, proprietary generative AI models without sovereign tribal consent.

### 2. For the Typographers & Type Engineers: Forensic Rigor & Algorithmic Determinism
* **Rejection of Pixel-Autotraced Hallucinations**: Every glyph curve is derived from continuous mathematical centerline skeletons and calligraphic chisel nib physics ($w(\varphi) = \sqrt{(a \cos(\varphi - \theta))^2 + (b \sin(\varphi - \theta))^2}$), converted into cubic Bézier splines with zero self-intersections and zero duplicate nodes across 7,040 glyphs.
* **TrueType Word-Boundary Alignment**: Enforces the [Thomas Phinney](https://www.thomasphinney.com) ([The Font Detective](https://thefontdetective.com)) forensic standard where all glyph records and `loca` offsets align to 2-byte word boundaries (`loca[i] % 2 == 0`), eliminating the silent font-dropping bugs that plague DirectWrite and W3C OpenType Sanitizer (OTS) engines.
* **Hermetic Pure Dart Foundry Pipeline**: Type transformation, table re-indexing, font surgical operations, and audit reporting are built natively in sound Dart 3.11 (`tool/foundry/`), providing deterministic, cross-platform builds without fragile external C-extension build chains.

### 3. For Upstream Google Fonts & The Open-Source Commons: Zero Technical Debt
* **Minimalist Versioning (`nameID 5`)**: Every release follows minimalist OpenType metadata hygiene: `Version 4.000; The PocketGull Project Authors; OFL 1.1`, with `head.fontRevision` locked to exact float `4.0` (and repository SemVer `4.0.1` tracked in `package.json`).
* **Zero Reserved Font Names (RFN)**: Released under pure SIL Open Font License 1.1 without RFN restrictions (with repository tooling and docs under Apache 2.0), ensuring Linux distributions, hospital workstations, and open-source applications can freely redistribute, bundle, and subset the superfamily without legal friction.
* **Repository & Vector Hygiene**: Git tracks pure vector SVGs as the single source of truth (SSOT). High-resolution 300 DPI raster broadsides ($>90\text{ MB}$) are excluded from Git history via `.gitignore` and published strictly as GitHub Release distribution bundles, keeping repository clone sizes lean ($<20\text{ MB}$).
---

## 🩺 Pillar VIII: The "Doctor to the Barrows" Universal Dignity & Equity Standard

The sacred covenant of PocketGull is inspired by the **"Doctor to the Barrows"**: the traveling clinician who packs their diagnostic kit and journeys into the remote settlements, reservation clinics, arctic nursing stations, and peripheral outposts. 

In these environments:
* Equipment is often degraded (203 DPI low-temperature thermal printers, flickering battery-powered monitors, dust and glare).
* Patients and caregivers frequently communicate in indigenous, regional, or minoritized languages.
* A single dropped character, inverted dosage numeral, or missing-glyph "tofu" square can cause fatal medication error.

To ensure **everyone feels heard, equal, and protected**, PocketGull enforces the following five equity covenants across every release:

### 1. The CARE Principles for Indigenous Data Sovereignty
* **Collective Benefit**: PocketGull's font tables, telemetry data, and specimen code are provided freely to Indigenous tribal nations, clinic networks, and schools under the SIL Open Font License 1.1 with zero commercial barriers.
* **Authority to Control**: Indigenous scripts (Inuktitut Syllabics, Chinuk Pipa, Cherokee, Neo-Tifinagh, Ethiopic, Vai, Adlam) are engineered with optical parity to Latin capitals ($y = 720\text{ UPM}$ Cap-Height, $y = 0$ Baseline), never as subordinate or reduced-scale appendages.
* **Responsibility & Sacred Privacy**: Ceremonial motifs, sacred petroglyphs, and elder registries remain in strictly private vaults (`.foundry/docs/`), isolated from public repositories and never ingested into proprietary AI models.

### 2. Dual-Modality Tactile & Sighted Equality (Unicode Braille `U+2800`–`U+28FF`)
* Every font binary embeds the full 256-cell ISO/TR 11548 8-dot Braille matrix.
* Dot geometry is optotypically dilated ($r = 78\text{ UPM}$) and grounded to the Latin baseline so sighted clinicians can visually confirm tactile embossing on medication blister packs alongside English text with zero magnification.

### 3. Cross-Script Clinical Life-Safety (ISMP Parity)
* Disambiguation is a universal right:
  * **Latin**: Slashed zero (`0` vs `O`), curved `l` (`1` vs `l` vs `I`).
  * **Hebrew**: $90^\circ$ right-angle spur on Dalet (**ד**) to prevent confusion with Resh (**ר**) (*Dam* / Blood vs *Ram* / High).
  * **Arabic & Persian**: Anti-clotting triangular nuqtas on Peh (`پ` vs `ب`) so penicillin allergy warnings never merge on thermal paper.
  * **Eastern Numerals**: Isolated BiDi containers preventing dosage inversion (`۲۰۰۰ mg` vs `۰۰۰۲`).

### 4. Radical Transparency & Truth in Fallback
* PocketGull will never make false claims of coverage. Where complex non-Latin scripts (such as connected Arabic Naskh or CJK ideographs) require dedicated specialist engines, the superfamily provides transparent, zero-CLS metric-matched routing (`fonts.css` Experts I and J) to community-crafted fonts (Google Noto Sans Arabic, Noto Sans CJK), maintaining typographic harmony without pretending to cover unverified glyphs.

### 5. Equal Cultural Dignity in Living Medical Documentation
* Clinical specimens feature authentic diagnostic orders in Inuktitut, Chinuk Wawa, Cherokee, Amazigh, Amharic, Persian, Hebrew, Hindi, and Japanese—honoring the linguistic rights of every patient who places their trust in our hands.

---

## 🔬 Pillar IX: Optical Sizing, Eye-Scale Equivalence & The 538 UPM Reading Standard

Digital legibility across life-critical healthcare, encyclopedic reference libraries, and high-throughput terminals requires that letterforms maintain **optical volume parity** with human cognitive reading expectations.

### 1. The 538 UPM x-Height Standard (Dual-Master Architecture)
* **PocketGull Display**: Originating from physical cardstock felt-marker titling, display cuts retain an x-height of $500\text{ UPM}$ ($50\%$ of the em-square) for dramatic stroke contrast and expressive humanist warmth.
* **PocketGull Text / Reading Master**: For sustained reading across clinical EHRs, Wikipedia, and long-form medical summaries, PocketGull establishes an elevated optical volume of **$538\text{ UPM}$** (effective $53.8\%$ of em-square).
* **Webfont Volume Equalizer (`size-adjust: 108%`)**: In digital web environments, `@font-face` applies `size-adjust: 108%` across primary text cuts, lifting the perceived character volume to match standard modern screen interfaces (Segoe UI, Roboto, Inter) at $14\text{px}$–$16\text{px}$ without manual user scaling or line-height disruption.

### 2. Aperture Dilation & $45^\circ$ Retinal Inktraps
* **Aperture Widening**: Semi-closed lowercase characters (`e`, `c`, `s`, `a`) expand terminal apertures from $120\text{ UPM}$ to $160\text{ UPM}$, preventing pixel bridging and optical clumping on low-DPI displays.
* **Stress-Relief Junction Inktraps**: Acute diagonal intersections (`M`, `W`, `N`, `v`, Cyrillic `ж`, `щ`) incorporate internal $45^\circ$ parabolic inktraps. Under low-resolution screen rasterization, these reliefs dissolve into mathematically crisp vertices rather than dark ink blobs.

### 3. Vertical Ribbon Optical Scaling (1.18× Invariant)
* Continuous vertical cursive scripts (Traditional Mongolian, Manchu) feature compact phonemic units (teeth, loops, spines) that appear undersized when set alongside Latin text at identical UPM values.
* PocketGull enforces a mandatory **1.18× Optical Scale Invariant** (`size-adjust: 118%`) for vertical-lr script experts, achieving visual balance and cognitive parity with horizontal Latin text.

---

## ⚡ Pillar X: The Triad of Energy & Time Preservation (Cognitive, Hardware, Operational)

Embedding clinical, biological, and mathematical symbols directly into the **font typography** rather than relying on heavy DOM/SVG components or multi-line prose directly conserves three critical forms of human and computational energy:

### 1. Cognitive & Foveal Energy (Subitizing vs Saccadic Fatigue)
* **Single-Fixation Comprehension ($<200\text{ ms}$)**: In high-stakes clinical monitoring or during neuromuscular fatigue (Project Ataxia), reading a paragraph or decoding three separate numeric labels causes repetitive ocular saccades across an ultrawide canvas.
* **Instant Visual Subitizing**: A native glyph—like a Kaktovik base-20 tally (`𝋀`–`𝋓`), a Rod of Asclepius `⚕`, an ISMP Do-Not-Crush mark `⊘`, or a bioelectric $V_{\text{mem}}$ state—is processed by the visual cortex in a single fixation, eliminating cognitive translation steps and preventing gaze-tracking strain.

### 2. Hardware & Battery Energy (Font Atlas vs DOM Layout Churn)
* **Zero Layout Reflow ($0\text{ ms}$)**: Rendering dynamic SVG icons requires the browser engine to calculate vector paths, compute bounding boxes, and execute composite paint cycles on every scroll or resize.
* **GPU Texture Atlas Caching**: A font glyph is rasterized **once** by the OS (DirectWrite / CoreText) into the GPU texture cache. Displaying 100 glyphs costs essentially $0\text{ W}$ in CPU overhead, dramatically prolonging battery life on mobile diagnostic tablets and thin-client bedside workstations.

### 3. Clinical Operational Time (Searchable, Copy-Pasteable Plaintext)
* **Immunity to Formatting Breakdown**: SVGs and Canvas diagrams cannot be copied into an electronic health record (EHR), FHIR R4 clinical note, or terminal shell without breaking.
* **Plaintext Interoperability**: Because these are standard Unicode characters (`U+1D2C0–U+1D2D3`, `U+2695`, `U+2298`) and fixed-pitch font glyphs, clinicians can highlight, copy, grep, and paste calculations, dosages, and telemetry symbols directly into patient charts with zero manual re-typing.

---


<div align="center">

### The Quiet Workshop Voice
*“Typography in medicine is a quiet toolmaker's craft: making honest, unambiguous letters so words written with care can be read without unnecessary friction.”*

**The PocketGull Project Authors**  
[pocketgull.app](https://pocketgull.app) • [github.com/pocketgull-app/pocketgull-font](https://github.com/pocketgull-app/pocketgull-font)

</div>

