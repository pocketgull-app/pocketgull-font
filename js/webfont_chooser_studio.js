/**
 * js/webfont_chooser_studio.js
 * ============================
 * Interactive Artisan Pro Font Pairing & Web Chooser Studio (Section 7 of artisan_foundry.html)
 * Pairs PocketGull's Artisan Pro Display/COLR/VF Editions (Botanica v3, Kinpaku 24k Gold,
 * Secession 1897 VF, Kumiko Shoji VF, Astrolabe 3-Color Orrery VF, and Lumen Edison & String-Lights)
 * + Open-Core Slab/Sans with free PocketGull body/telemetry workhorses, Adobe Fonts, or Google Fonts.
 *
 * Security Invariants:
 * - Zero .innerHTML interpolation (100% createElement + textContent DOM construction)
 * - External script loaded under CSP script-src 'self' (zero inline script hash drift)
 */

(function initArtisanProPairingStudio() {
  'use strict';

  const state = {
    edition: 'botanica',  // 'botanica' | 'kinpaku' | 'secession' | 'kumiko' | 'astrolabe' | 'lumen' | 'opencore'
    companion: 'native',  // 'native' | 'adobe' | 'google'
    surface: 'auto'       // 'auto' | 'dark' | 'parchment'
  };

  const EDITIONS = {
    botanica: {
      badge: '1. Botanica\u2122 v3 ($29 Pro Pack \u00b7 Herbarium Drop-Cap)',
      defaultSurface: 'parchment',
      isDropCap: true,
      dropCapChar: 'F',
      headlineText: 'LORA OF THE CASCADIAN WATERSHED',
      eyebrow: 'BOTANICAL MONOGRAPH \u2022 PLATE IV \u2022 HERBARIUM INITIALS (>48px)',
      displayFamily: "'PocketGull Botanica', Georgia, serif",
      displayPalette: '',
      displayVar: '',
      displaySize: '2.05rem',
      accentLight: '#14532d',
      accentDark: '#6ee7b7',
      bodyText: 'ourteen hundred meters above the tidal estuary, perennial fireweed and wild briar rose anchor volcanic scree. Pairing an expressive >48px Botanica herbarium initial with a calm 16px transitional serif honors Robert Bringhurst\u2019s rule: let display ornament invite the eye while unhurried body proportions carry extended reading.',
      specLine: 'SPECIMEN 01lI-0O-2Z  \u2502  ELEV 1,420 m  \u2502  \u2766 U+2766 ALDINE IVY  \u2502  rychl\u00e1 hn\u011bd\u00e1 li\u0161ka',
      nativeBody: { name: 'PocketGull Serif VF (16px Free SIL OFL)', cssFamily: "'PocketGull Serif', Georgia, serif", cssImport: '' },
      adobeBody: { name: 'Adobe Fonts: Minion 3 / Arno Pro (opsz 12-16)', cssFamily: "'minion-3', 'arno-pro', 'PocketGull Serif', Georgia, serif", kitNote: 'minion-3 (Caption/Text opsz)' },
      googleBody: { name: 'Google Fonts: Source Serif 4 (opsz 8..60)', cssFamily: "'Source Serif 4', 'PocketGull Serif', Georgia, serif", gfParam: 'Source+Serif+4:opsz,wght@8..60,400..600' },
      whyPairing: 'Contrast Pairing (Google Design Sec. 7): Botanica\u2019s climbing phyllotaxis vine flourishes at drop-cap scale (>=48px), while a medium-contrast Transitional Serif keeps 5+ paragraph essays effortless.',
      ctaLabel: 'License Botanica\u2122 v3 Pro Pack \u2014 $29 \u2192',
      ctaHref: 'https://buy.stripe.com/14A14o1eqfIhcjp1zR33W00',
      woff2File: 'PocketGull-Botanica.woff2'
    },
    kinpaku: {
      badge: '2. Kinpaku\u2122 24k Gold COLR ($29 Pro Pack \u00b7 4-Palette Lacquer)',
      defaultSurface: 'dark',
      isDropCap: false,
      headlineText: 'KINPAKU \u2022 QUIET SANCTUARY',
      eyebrow: 'KURO-URUSHI LACQUER \u2022 24K GOLD COLR/CPAL + 385 DARK-MODE IRRD',
      displayFamily: "'PocketGull Kinpaku', 'PocketGull Kintsugi Gold', 'PocketGull Bold', sans-serif",
      displayPalette: '--kinpaku-obsidian',
      displayPaletteLight: '--kinpaku-washi',
      displayVar: '',
      displaySize: '2.35rem',
      accentLight: '#92400e',
      accentDark: '#fbbf24',
      bodyText: 'Engineered from avian trabecular bone joinery inlaid with 24k Kinpaku gold leaf. On dark obsidian surfaces, pairing a luminous COLR display masthead (>28px) with a low-contrast humanist sans dialed back to weight 385 cancels OLED retinal halation across hospitality, tea-house, and gallery interfaces.',
      specLine: 'ECO-INK -45.8% LCA  \u2502  CPAL PALETTES: 0..3  \u2502  BATCH 500 mg / 08:30  \u2502  d\u00ed\u0142\u0119\u0301\u0119\u0301 \u00b7 \u0142 \u0294',
      nativeBody: { name: 'PocketGull Regular (wght 385 Dark IRRD \u00b7 Free SIL OFL)', cssFamily: "'PocketGull', system-ui, sans-serif", cssImport: '' },
      adobeBody: { name: 'Adobe Fonts: Acumin Variable Concept (wght 350-400)', cssFamily: "'acumin-variable', 'PocketGull', sans-serif", kitNote: 'acumin-variable (High x-height, Low contrast)' },
      googleBody: { name: 'Google Fonts: Work Sans (wght 380-400)', cssFamily: "'Work Sans', 'PocketGull', sans-serif", gfParam: 'Work+Sans:wght@300..600' },
      whyPairing: 'Luminance & Weight Harmony (Google Design Sec. 3 & 4): Multi-layer 24k gold struts carry high visual density above 28px; pairing with an open-aperture humanist sans at <=16px prevents visual competition.',
      ctaLabel: 'License Kinpaku\u2122 24k Gold Pro Pack \u2014 $29 \u2192',
      ctaHref: 'https://buy.stripe.com/3cI00k5uG7bLbflemD33W01',
      woff2File: 'PocketGull-Kinpaku.woff2'
    },
    secession: {
      badge: '3. Secession\u2122 1897 Carved Tile VF ($29 Pro Pack \u00b7 19 KB COLR VF)',
      defaultSurface: 'parchment',
      isDropCap: false,
      headlineText: 'Secession Vienna 1897',
      eyebrow: 'ARCHITECTURAL EXHIBITION \u2022 CARVED TILE COLR VF (PULS \u00d7 PIVT)',
      displayFamily: "'PocketGull Secession VF', 'PocketGull Secession', Georgia, serif",
      displayPalette: '--secession-vf-obsidian',
      displayPaletteLight: '--secession-vf-obsidian',
      displayVar: "'PULS' 50, 'PIVT' 0",
      displaySize: '2.45rem',
      accentLight: '#78531a',
      accentDark: '#fcd34d',
      bodyText: 'Mixed-case letters flip figure-ground polarity inside zero-CLS architectural tiles at just 19.4 KB WOFF2. Pair Secession exhibition banners with a disciplined Slab or Geometric/Humanist Sans subhead and clean proportional lining numerals for museum catalogs, book jackets, and cultural institutions.',
      specLine: 'GALLERY IV \u2022 19.4 KB WOFF2  \u2502  0 CLS TILE LOCK  \u2502  HOURS 10:00\u201318:00  \u2502  rychl\u00e1 hn\u011bd\u00e1 li\u0161ka',
      nativeBody: { name: 'PocketGull Slab + PocketGull Regular (Free SIL OFL)', cssFamily: "'PocketGull', system-ui, sans-serif", cssImport: '' },
      adobeBody: { name: 'Adobe Fonts: Futura PT / Neue Haas Grotesk Text', cssFamily: "'futura-pt', 'neue-haas-grotesk-text', 'PocketGull', sans-serif", kitNote: 'futura-pt / neue-haas-grotesk-text' },
      googleBody: { name: 'Google Fonts: Libre Franklin (wght 400..700)', cssFamily: "'Libre Franklin', 'PocketGull', sans-serif", gfParam: 'Libre+Franklin:wght@400..700' },
      whyPairing: 'Figure-Ground Contrast (Google Design Sec. 4 & 7): Because Secession tiles frame each glyph as architectural masonry, an unadorned sans-serif body creates crisp negative-space breathing room (Ma).',
      ctaLabel: 'License Secession\u2122 1897 VF Pro Pack \u2014 $29 \u2192',
      ctaHref: 'https://buy.stripe.com/28E14p1neflA9fz50ybV608',
      woff2File: 'PocketGull-Secession-VF.woff2'
    },
    kumiko: {
      badge: '4. Kumiko\u2122 Shoji Wood-Lattice VF ($29 Pro Pack \u00b7 12.7 KB COLR VF)',
      defaultSurface: 'parchment',
      isDropCap: false,
      headlineText: '|7"Quiet Craft"~|',
      eyebrow: 'HINOKI JOINERY & TASTING MENU \u2022 12.7 KB VARIABLE COLR LATTICE',
      displayFamily: "'PocketGull Kumiko VF', 'PocketGull Kumiko', monospace",
      displayPalette: '--kumiko-vf-shousugiban',
      displayPaletteLight: '--kumiko-vf-hinoki',
      displayVar: "'PULS' 50, 'PIVT' 0",
      displaySize: '1.95rem',
      accentLight: '#854d0e',
      accentDark: '#fde68a',
      bodyText: 'At just 12.7 KB, Kumiko weaves ten authentic Asanoha and Seigaiha cedar lattices directly around stationary English words and embracing calt quotes. Anchor shoji section headers with PocketGull Regular descriptions and fixed 600 UPM PocketGull Mono dimensions or tasting-menu prices.',
      specLine: 'KERF 1.20 mm  \u2502  CHAMFER 22.5\u00b0 / 60.0\u00b0  \u2502  COURSE 04 \u00b7 $29  \u2502  \u25a2 \u25c6 \u25cf 600 UPM',
      nativeBody: { name: 'PocketGull Regular + PocketGull Mono (Free SIL OFL)', cssFamily: "'PocketGull', system-ui, sans-serif", cssImport: '' },
      adobeBody: { name: 'Adobe Fonts: Myriad Variable / Source Han Sans', cssFamily: "'myriad-variable', 'PocketGull', sans-serif", kitNote: 'myriad-variable (Clean humanist joinery)' },
      googleBody: { name: 'Google Fonts: Cabin / Noto Sans (Humanist)', cssFamily: "'Cabin', 'PocketGull', sans-serif", gfParam: 'Cabin:wght@400..700' },
      whyPairing: 'Grid & Tactile Warmth (Octavio Pardo a/g & Tabular Figures): Kumiko\u2019s fixed-pitch wooden ribbing locks onto tabular columns while PocketGull\u2019s 25 UPM felt-marker corner radii echo hand-planed cedar.',
      ctaLabel: 'License Kumiko\u2122 Shoji VF Pro Pack \u2014 $29 \u2192',
      ctaHref: 'https://buy.stripe.com/6oU14pc1S4GW4Zj9gObV607',
      woff2File: 'PocketGull-Kumiko-VF.woff2'
    },
    astrolabe: {
      badge: '5. Astrolabe\u2122 3-Color Orrery VF ($49 Suite Exclusive \u00b7 16.8 KB)',
      defaultSurface: 'dark',
      isDropCap: false,
      headlineText: '|3#"Starlight"#3|',
      eyebrow: 'MIDNIGHT OBSERVATORY \u2022 3-COLOR BRASS ORRERY VF + EPHEMERIS MONO',
      displayFamily: "'PocketGull Astrolabe VF', monospace",
      displayPalette: '--astrolabe-midnight',
      displayPaletteLight: '--astrolabe-greenwich',
      displayVar: "'PULS' 50, 'PIVT' 0",
      displaySize: '1.95rem',
      accentLight: '#1e3a8a',
      accentDark: '#fde68a',
      bodyText: 'Selective kinetic variation lets interlocking brass orrery gears and embracing quotes orbit at 0.1 Hz while core letters stand rock-steady. Pair Astrolabe chapter banners with a scholarly serif narrative and 600 UPM PocketGull Mono tabular right-ascension coordinates.',
      specLine: 'RA 18h 36m 56.3s  \u2502  DEC +38\u00b0 47\u2032 01\u2033  \u2502  MAG 0.03  \u2502  16.8 KB WOFF2',
      nativeBody: { name: 'PocketGull Serif VF + PocketGull Mono (Free SIL OFL)', cssFamily: "'PocketGull Serif', Georgia, serif", cssImport: '' },
      adobeBody: { name: 'Adobe Fonts: Warnock Pro / Source Serif 4 VF', cssFamily: "'warnock-pro', 'source-serif-4-variable', 'PocketGull Serif', serif", kitNote: 'warnock-pro (Display/Text optical subfamilies)' },
      googleBody: { name: 'Google Fonts: EB Garamond / Spectral', cssFamily: "'Spectral', 'PocketGull Serif', Georgia, serif", gfParam: 'Spectral:wght@400;600' },
      whyPairing: 'Renaissance Instrument + Scholarly Press: Astrolabe\u2019s 3-color brass & lapis CPAL plates evoke 16th-century celestial folios, pairing naturally with old-style/transitional serifs and tabular ephemeris digits.',
      ctaLabel: 'Unlock Astrolabe\u2122 in Complete 5-Edition Suite \u2014 $49 \u2192',
      ctaHref: 'https://buy.stripe.com/cNibJ21eqcw5dntguL33W02',
      woff2File: 'PocketGull-Astrolabe-VF.woff2'
    },
    lumen: {
      badge: '6. Lumen\u2122 Edison & String-Lights COLR ($49 Suite Bonus \u00b7 9 CPAL Palettes)',
      defaultSurface: 'dark',
      isDropCap: false,
      headlineText: 'BISTRO LUMEN \u2022 PATIO & MARQUEE',
      eyebrow: 'WARM TUNGSTEN EDISON & BARYTA LETTERPRESS \u2022 YEAR-ROUND & HOLIDAY COLR',
      displayFamily: "'PocketGull Lumen COLR', 'PocketGull Bold', sans-serif",
      displayPalette: '--lumen-edison',
      displayPaletteLight: '--lumen-letterpress',
      displayVar: '',
      displaySize: '2.3rem',
      accentLight: '#1e3d2f',
      accentDark: '#fbbf24',
      bodyText: 'Warm 2200K Edison filaments and brass sockets switch cleanly to deep forest Baryta letterpress ink on light menus. Engineered for year-round patio bistros, indie cinema marquees, wedding invitations, and winter festivities\u2014paired with calm 16px body prose and tabular reservation times.',
      specLine: 'PATIO TABLE 08 \u2022 19:30  \u2502  CPAL: 0 EDISON / 3 LETTERPRESS  \u2502  ss01\u2013ss06 + TNGL VF',
      nativeBody: { name: 'PocketGull Regular (wght 385 Dark IRRD \u00b7 Free SIL OFL)', cssFamily: "'PocketGull', system-ui, sans-serif", cssImport: '' },
      adobeBody: { name: 'Adobe Fonts: Freight Text Pro / Acumin VF', cssFamily: "'freight-text-pro', 'acumin-variable', 'PocketGull', serif", kitNote: 'freight-text-pro / acumin-variable' },
      googleBody: { name: 'Google Fonts: Lora / Plus Jakarta Sans', cssFamily: "'Lora', 'PocketGull Serif', Georgia, serif", gfParam: 'Lora:wght@400;600' },
      whyPairing: 'Hospitality & Marquee Contrast (Google Design Sec. 2 & 4): Bulb-strung marquee capitals command attention at >=28px; pairing with an unhurried humanist sans or warm menu serif keeps wine lists, tickets, and seasonal cards crystal clear.',
      ctaLabel: 'Unlock Lumen\u2122 + All 5 Editions ($49 Suite) \u2192',
      ctaHref: 'https://buy.stripe.com/cNibJ21eqcw5dntguL33W02',
      woff2File: 'PocketGull-Lumen-COLR.woff2'
    },
    opencore: {
      badge: '7. Open-Core Superfamily (Free SIL OFL 1.1 \u00b7 Clinical & Technical)',
      defaultSurface: 'dark',
      isDropCap: false,
      headlineText: 'Calm Clinical & Editorial Hierarchy',
      eyebrow: 'SUPERFAMILY SIMILARITY PAIRING \u2022 SLAB BOLD (>20px) + REGULAR + MONO',
      displayFamily: "'PocketGull Slab', 'PocketGull Bold', sans-serif",
      displayPalette: '',
      displayPaletteLight: '',
      displayVar: '',
      displaySize: '2.05rem',
      accentLight: '#0f766e',
      accentDark: '#38bdf8',
      bodyText: 'For long-lived applications, documentation portals, and EHR workstations, PocketGull\u2019s free SIL OFL 1.1 superfamily covers every optical tier natively: Slab Bold headlines, Louise Sloan 5:1 Regular body text, ISMP disambiguated dosages (500 mg, IL-6, IgA), and 256-cell tactile Braille.',
      specLine: '[HR 072 bpm] [SpO2 099%]  \u2502  ISMP: 0/O 1/l/I 2/Z  \u2502  \u14aa\u152d\u202f\u1431\u14aa\u1455\u14ef\u140f\u1423  \u2502  \u281d\u2815\u2817',
      nativeBody: { name: 'PocketGull Regular + PocketGull Mono (Free SIL OFL)', cssFamily: "'PocketGull', system-ui, sans-serif", cssImport: '' },
      adobeBody: { name: 'Adobe Fonts: Source Serif 4 / Acumin VF Hybrid', cssFamily: "'source-serif-4-variable', 'PocketGull', sans-serif", kitNote: 'Set Kit Character Set -> All Characters' },
      googleBody: { name: 'Google Fonts: Merriweather / Source Serif 4', cssFamily: "'Merriweather', 'PocketGull Serif', serif", gfParam: 'Merriweather:wght@400;700' },
      whyPairing: 'Superfamily Cohesion (Google Design Sec. 1, 5 & 7): Shared 540 UPM x-height, unified vertical metrics (0 CLS), and pan-script diacritics prevent the browser auto-translate "ransom note effect."',
      ctaLabel: 'Support Open Foundry w/ 5-Edition Pro Suite \u2014 $49 \u2192',
      ctaHref: 'https://buy.stripe.com/cNibJ21eqcw5dntguL33W02',
      woff2File: 'PocketGull-VF.woff2'
    }
  };

  function resolveIsDark(ed) {
    if (state.surface === 'dark') return true;
    if (state.surface === 'parchment') return false;
    return ed.defaultSurface === 'dark';
  }

  function buildCodeSnippet(ed, isDark) {
    const comp = state.companion === 'adobe' ? ed.adobeBody : (state.companion === 'google' ? ed.googleBody : ed.nativeBody);
    const activePal = isDark ? ed.displayPalette : (ed.displayPaletteLight || ed.displayPalette);
    const lines = [];

    if (state.companion === 'native') {
      lines.push('/* 100% Self-Hosted / jsDelivr Open-Core + Artisan Pro WOFF2 (Zero Third-Party Pings) */');
      lines.push('<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/pocketgull-app/pocketgull-font@4.1.0/fonts.css" crossorigin="anonymous">');
    } else if (state.companion === 'adobe') {
      lines.push('/* Hybrid Pairing: PocketGull Artisan Pro Display + Adobe Fonts (use.typekit.net) */');
      lines.push('/* TIP: In Adobe Web Project, switch Character Set -> "All Characters" to avoid fallback gaps */');
      lines.push('<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/pocketgull-app/pocketgull-font@4.1.0/fonts.css" crossorigin="anonymous">');
      lines.push('<link rel="stylesheet" href="https://use.typekit.net/YOUR_KIT_ID.css">');
    } else {
      lines.push('/* Hybrid Pairing: PocketGull Artisan Pro Display + Open Google Fonts Body */');
      lines.push('<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/pocketgull-app/pocketgull-font@4.1.0/fonts.css" crossorigin="anonymous">');
      lines.push(`<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=${comp.gfParam}&display=swap">`);
    }

    lines.push('');
    if (state.edition === 'lumen') {
      lines.push("@font-face { font-family: 'PocketGull Lumen COLR'; src: url('/christmas-lights/fonts/PocketGull-Lumen-COLR.woff2') format('woff2'); font-display: swap; }");
      lines.push(`@font-palette-values ${activePal} { font-family: 'PocketGull Lumen COLR'; base-palette: ${isDark ? 0 : 3}; }`);
    }
    if (ed.isDropCap) {
      lines.push(`.artisan-dropcap { font-family: ${ed.displayFamily}; font-size: 4.25rem; float: left; line-height: 0.86; padding-right: 0.14em; }`);
    } else {
      const palRule = activePal ? ` font-palette: ${activePal};` : '';
      const varRule = ed.displayVar ? ` font-variation-settings: ${ed.displayVar};` : '';
      lines.push(`.artisan-headline { font-family: ${ed.displayFamily};${palRule}${varRule} }`);
    }
    lines.push(`.paired-body { font-family: ${comp.cssFamily}; font-weight: ${isDark ? '385' : '400'}; font-optical-sizing: auto; }`);
    lines.push(".paired-specs { font-family: 'PocketGull Mono', monospace; font-variant-numeric: tabular-nums slashed-zero; }");

    if (state.companion === 'adobe') {
      lines.push("/* Observatory 125+ CSP: style-src 'self' https://use.typekit.net https://p.typekit.net; font-src 'self' https://use.typekit.net https://cdn.jsdelivr.net; img-src 'self' https://p.typekit.net data:; */");
    } else if (state.companion === 'google') {
      lines.push("/* Observatory 125+ CSP: style-src 'self' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com https://cdn.jsdelivr.net; */");
    } else {
      lines.push("/* Observatory 125+ CSP: style-src 'self' https://cdn.jsdelivr.net; font-src 'self' https://cdn.jsdelivr.net; */");
    }
    return lines.join('\n');
  }

  function init() {
    const root = document.getElementById('font-pairing-studio');
    if (!root) return;

    const previewCard = document.getElementById('pairing-preview-card');
    const previewEyebrow = document.getElementById('pairing-preview-eyebrow');
    const previewHeadWrap = document.getElementById('pairing-preview-headwrap');
    const previewBodyWrap = document.getElementById('pairing-preview-bodywrap');
    const previewSpecs = document.getElementById('pairing-preview-specs');
    const metaDisplay = document.getElementById('pairing-meta-display');
    const metaCompanion = document.getElementById('pairing-meta-companion');
    const whyText = document.getElementById('pairing-why-text');
    const cssPre = document.getElementById('pairing-css-snippet');
    const btnCopy = document.getElementById('btn-pairing-copy');
    const ctaPrimary = document.getElementById('btn-pairing-stripe-cta');

    function render() {
      const ed = EDITIONS[state.edition] || EDITIONS.botanica;
      const isDark = resolveIsDark(ed);
      const comp = state.companion === 'adobe' ? ed.adobeBody : (state.companion === 'google' ? ed.googleBody : ed.nativeBody);
      const accent = isDark ? ed.accentDark : ed.accentLight;
      const activePal = isDark ? ed.displayPalette : (ed.displayPaletteLight || ed.displayPalette);

      if (previewCard) {
        previewCard.style.background = isDark ? '#0b1220' : '#f8f5ec';
        previewCard.style.color = isDark ? '#f8fafc' : '#1c1917';
        previewCard.style.borderColor = isDark ? 'rgba(251, 191, 36, 0.45)' : '#b89448';
      }

      if (previewEyebrow) {
        previewEyebrow.textContent = ed.eyebrow;
        previewEyebrow.style.color = accent;
      }

      if (previewHeadWrap && previewBodyWrap) {
        previewHeadWrap.replaceChildren();
        previewBodyWrap.replaceChildren();

        if (ed.isDropCap) {
          const subTitle = document.createElement('div');
          subTitle.textContent = ed.dropCapChar + ed.headlineText;
          subTitle.style.fontFamily = "'PocketGull Slab', 'PocketGull Bold', serif";
          subTitle.style.fontSize = '1.15rem';
          subTitle.style.fontWeight = '700';
          subTitle.style.letterSpacing = '0.04em';
          subTitle.style.marginBottom = '0.6rem';
          subTitle.style.color = isDark ? '#e2e8f0' : '#292524';
          previewHeadWrap.appendChild(subTitle);

          const p = document.createElement('p');
          p.setAttribute('contenteditable', 'true');
          p.setAttribute('spellcheck', 'false');
          p.style.fontFamily = comp.cssFamily;
          p.style.fontSize = '1.03rem';
          p.style.lineHeight = '1.68';
          p.style.fontWeight = isDark ? '385' : '400';

          const dc = document.createElement('span');
          dc.textContent = ed.dropCapChar;
          dc.style.fontFamily = ed.displayFamily;
          dc.style.fontSize = '4.25rem';
          dc.style.lineHeight = '0.86';
          dc.style.float = 'left';
          dc.style.paddingRight = '0.16em';
          dc.style.paddingTop = '0.04em';
          dc.style.color = accent;

          p.appendChild(dc);
          p.appendChild(document.createTextNode(ed.bodyText));
          previewBodyWrap.appendChild(p);
        } else {
          const h = document.createElement('div');
          h.setAttribute('contenteditable', 'true');
          h.setAttribute('spellcheck', 'false');
          h.textContent = ed.headlineText;
          h.style.fontFamily = ed.displayFamily;
          h.style.fontSize = ed.displaySize;
          h.style.lineHeight = '1.18';
          h.style.fontWeight = '800';
          if (activePal) h.style.fontPalette = activePal;
          if (ed.displayVar) h.style.fontVariationSettings = ed.displayVar;
          if (!activePal) h.style.color = isDark ? '#ffffff' : '#1c1917';
          previewHeadWrap.appendChild(h);

          const p = document.createElement('p');
          p.setAttribute('contenteditable', 'true');
          p.setAttribute('spellcheck', 'false');
          p.textContent = ed.bodyText;
          p.style.fontFamily = comp.cssFamily;
          p.style.fontSize = '1.0rem';
          p.style.lineHeight = '1.65';
          p.style.fontWeight = isDark ? '385' : '400';
          p.style.color = isDark ? '#e2e8f0' : '#292524';
          previewBodyWrap.appendChild(p);
        }
      }

      if (previewSpecs) {
        previewSpecs.textContent = ed.specLine;
        previewSpecs.style.background = isDark ? 'rgba(3, 7, 18, 0.72)' : 'rgba(28, 25, 23, 0.07)';
        previewSpecs.style.color = isDark ? '#7dd3fc' : '#44403c';
        previewSpecs.style.borderColor = isDark ? 'rgba(56, 189, 248, 0.25)' : 'rgba(120, 92, 42, 0.28)';
      }

      if (metaDisplay) metaDisplay.textContent = 'Display (>24px): ' + ed.badge;
      if (metaCompanion) metaCompanion.textContent = 'Body & Data (<=16px): ' + comp.name + ' + PocketGull Mono (600 UPM)';
      if (whyText) whyText.textContent = ed.whyPairing;
      if (cssPre) cssPre.textContent = buildCodeSnippet(ed, isDark);

      if (ctaPrimary) {
        ctaPrimary.textContent = ed.ctaLabel;
        ctaPrimary.setAttribute('href', ed.ctaHref);
      }
    }

    root.querySelectorAll('[data-pair-group]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const grp = btn.getAttribute('data-pair-group');
        const val = btn.getAttribute('data-pair-val');
        if (!grp || !val) return;
        state[grp] = val;
        root.querySelectorAll(`[data-pair-group="${grp}"]`).forEach((b) => {
          const active = b === btn;
          b.classList.toggle('active', active);
          b.setAttribute('aria-pressed', active ? 'true' : 'false');
        });
        render();
      });
    });

    if (btnCopy && cssPre) {
      btnCopy.addEventListener('click', () => {
        const txt = cssPre.textContent || '';
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(txt).then(() => {
            btnCopy.textContent = '\u2713 Copied CSS + CSP';
            setTimeout(() => { btnCopy.textContent = 'Copy CSS & CSP'; }, 1800);
          }).catch(() => {});
        }
      });
    }

    render();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
