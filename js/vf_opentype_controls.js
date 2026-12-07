/**
 * PocketGull v4.0 — Interactive Variable Font OpenType, Bionic Fixation & 2D Kinematic Matrix
 * ===========================================================================================
 * CSP-clean ('self'), pure textContent / DOM node controller driving:
 * 1. Composable OpenType GSUB features (`calt`, `tnum`, `ss01`, `cv11`) + `BASE` v1.0 guides.
 * 2. Real-time Bionic Saccadic Word-Prefix Fixation (`BION: 0..1` -> leading ~45% syllable anchor).
 * 3. 240-Pair Orthogonal `X x Y` Kinematic Design-Space Matrix (4 curated lenses + custom X/Y pickers).
 */
(function () {
  'use strict';

  const MULTISCRIPT_BASE_SAMPLE =
    'Rx 500mg • Code 0 • 120/80 mmHg • ᐏန် • ب • ⠿';

  const AXIS_META = {
    wght: { id: 'wght', sliderId: 'slider-wght', min: 100, max: 900, def: 400, step: 10, unit: '', label: 'Weight' },
    wdth: { id: 'wdth', sliderId: 'slider-wdth', min: 75, max: 100, def: 100, step: 1, unit: '%', label: 'Width' },
    slnt: { id: 'slnt', sliderId: 'slider-slnt', min: -10.5, max: 0, def: 0, step: 0.5, unit: '°', label: 'Slant' },
    opsz: { id: 'opsz', sliderId: 'slider-opsz', min: 6, max: 72, def: 36, step: 1, unit: 'pt', label: 'OptSize' },
    SOFT: { id: 'SOFT', sliderId: 'slider-SOFT', min: 0, max: 1, def: 0, step: 0.05, unit: '', label: 'Cushion' },
    HLNG: { id: 'HLNG', sliderId: 'slider-HLNG', min: 0, max: 1, def: 0, step: 0.05, unit: '', label: 'Healing' },
    APTR: { id: 'APTR', sliderId: 'slider-APTR', min: 0, max: 1, def: 0, step: 0.05, unit: '', label: 'Aperture' },
    SMRN: { id: 'SMRN', sliderId: 'slider-SMRN', min: 0, max: 1, def: 0, step: 0.05, unit: '', label: 'ISMP' },
    THRM: { id: 'THRM', sliderId: 'slider-THRM', min: 0, max: 1, def: 0, step: 0.05, unit: '', label: 'Thermal' },
    BION: { id: 'BION', sliderId: 'slider-BION', min: 0, max: 1, def: 0, step: 0.05, unit: '', label: 'Bionic' },
    GRAV: { id: 'GRAV', sliderId: 'slider-GRAV', min: 0, max: 1, def: 0, step: 0.05, unit: '', label: 'Gravity' },
    BOUM: { id: 'BOUM', sliderId: 'slider-BOUM', min: 0, max: 1, def: 0, step: 0.05, unit: '', label: 'Bouma' },
    CHIS: { id: 'CHIS', sliderId: 'slider-CHIS', min: 0, max: 45, def: 0, step: 1, unit: '°', label: 'Chisel' },
    NUQT: { id: 'NUQT', sliderId: 'slider-NUQT', min: 0, max: 1, def: 0, step: 0.05, unit: '', label: 'Nuqta' },
    INUK: { id: 'INUK', sliderId: 'slider-INUK', min: 0, max: 1, def: 0, step: 0.05, unit: '', label: 'Inuktitut' },
    BRLS: { id: 'BRLS', sliderId: 'slider-BRLS', min: 40, max: 96, def: 78, step: 2, unit: '', label: 'Braille' },
  };

  const MATRIX_LENSES = {
    geararts: {
      key: 'geararts',
      title: 'GearArts Studio',
      x: 'CHIS',
      y: 'SOFT',
      quadrants: {
        tl: 'Plush Felt Marker',
        tr: 'Soft Calligraphic',
        bl: 'Crisp Fineliner',
        br: '45° Broad Chisel',
      },
    },
    frutiger: {
      key: 'frutiger',
      title: 'Frutiger Grid',
      x: 'wght',
      y: 'wdth',
      quadrants: {
        tl: 'Normal Hairline',
        tr: 'Wide Black 900',
        bl: 'Condensed 100',
        br: 'Condensed Telemetry',
      },
    },
    optics: {
      key: 'optics',
      title: 'Clinical Optics',
      x: 'opsz',
      y: 'THRM',
      quadrants: {
        tl: '203 DPI Rx Label',
        tr: 'Halation Display',
        bl: 'Micro Clean 6pt',
        br: '72pt Wayfinding',
      },
    },
    neuro: {
      key: 'neuro',
      title: 'Neuro-Reading',
      x: 'BOUM',
      y: 'BION',
      quadrants: {
        tl: 'Dense Saccadic',
        tr: 'Full Neuro-Flow',
        bl: 'Standard Prose',
        br: 'Bouma Uncrowded',
      },
    },
  };

  const ALL_AXIS_IDS = Object.keys(AXIS_META);

  function readAxisValues() {
    const map = {};
    for (const id of ALL_AXIS_IDS) {
      const el = document.getElementById(AXIS_META[id].sliderId);
      map[id] = el ? parseFloat(el.value) : AXIS_META[id].def;
    }
    return map;
  }

  function buildVariationString(overrides) {
    const vals = Object.assign(readAxisValues(), overrides || {});
    return ALL_AXIS_IDS.map((id) => `'${id}' ${vals[id]}`).join(', ');
  }

  function quantizeAxisVal(cfg, raw) {
    const clamped = Math.max(cfg.min, Math.min(cfg.max, raw));
    if (cfg.step >= 1) {
      return Math.round(clamped / cfg.step) * cfg.step;
    }
    return Number((Math.round(clamped / cfg.step) * cfg.step).toFixed(2));
  }

  function formatAxisVal(cfg, val) {
    const numStr = cfg.step >= 1 ? String(Math.round(val)) : Number(val).toFixed(2);
    return numStr + cfg.unit;
  }

  function applyBionicWordFixation(vfText, bionVal, baseWght, hlngVal) {
    if (!vfText || document.activeElement === vfText) return;
    if (hlngVal >= 0.5) return;

    if (!vfText.dataset.rawText) {
      vfText.dataset.rawText = (vfText.textContent || '').trim();
    }
    const raw = vfText.dataset.rawText || vfText.textContent || '';

    if (bionVal <= 0.02) {
      if (vfText.querySelector('.pg-bion-head')) {
        vfText.textContent = raw;
      }
      return;
    }

    const headWght = Math.min(900, Math.round(baseWght + bionVal * 380));
    const tailWght = Math.max(180, Math.round(baseWght - bionVal * 90));
    const headFvs = buildVariationString({ wght: headWght, BION: Number(bionVal.toFixed(2)) });
    const tailFvs = buildVariationString({ wght: tailWght, BION: 0 });
    const tailAlpha = (1 - bionVal * 0.22).toFixed(2);

    const frag = document.createDocumentFragment();
    const tokens = raw.split(/(\s+)/);
    for (const tok of tokens) {
      if (!tok) continue;
      if (/^\s+$/.test(tok)) {
        frag.appendChild(document.createTextNode(tok));
        continue;
      }
      const chars = Array.from(tok);
      const alphaCount = chars.filter((c) => /[\p{L}\p{N}]/u.test(c)).length;
      if (alphaCount < 2) {
        const s = document.createElement('span');
        s.className = 'pg-bion-head';
        s.style.fontVariationSettings = headFvs;
        s.style.fontWeight = '400';
        s.textContent = tok;
        frag.appendChild(s);
        continue;
      }
      const targetFix = Math.max(1, Math.ceil(alphaCount * 0.45));
      let seenAlpha = 0;
      let splitIdx = 0;
      for (let i = 0; i < chars.length; i++) {
        if (/[\p{L}\p{N}]/u.test(chars[i])) seenAlpha++;
        splitIdx = i + 1;
        if (seenAlpha >= targetFix) break;
      }
      const headStr = chars.slice(0, splitIdx).join('');
      const tailStr = chars.slice(splitIdx).join('');

      const headSpan = document.createElement('span');
      headSpan.className = 'pg-bion-head';
      headSpan.style.fontVariationSettings = headFvs;
      headSpan.style.fontWeight = '400';
      headSpan.textContent = headStr;
      frag.appendChild(headSpan);

      if (tailStr) {
        const tailSpan = document.createElement('span');
        tailSpan.className = 'pg-bion-tail';
        tailSpan.style.fontVariationSettings = tailFvs;
        tailSpan.style.fontWeight = '400';
        tailSpan.style.opacity = tailAlpha;
        tailSpan.textContent = tailStr;
        frag.appendChild(tailSpan);
      }
    }

    vfText.replaceChildren(frag);
  }

  function initVfOpentypeControls() {
    const vfText = document.getElementById('vf-playground-text');
    const readout = document.getElementById('vf-feature-readout');
    const btnCalt = document.getElementById('vfFeatCalt');
    const btnTnum = document.getElementById('vfFeatTnum');
    const btnSs01 = document.getElementById('vfFeatSs01');
    const btnBase = document.getElementById('vfFeatBase');

    if (!vfText || !readout || !btnCalt || !btnTnum || !btnSs01 || !btnBase) {
      return;
    }

    const state = {
      calt: true,
      tnum: false,
      ss01: false,
      baseGuides: false,
      savedTextBeforeBase: null,
      baselineBoxHeight: null,
      lensKey: 'geararts',
      xAxisKey: 'CHIS',
      yAxisKey: 'SOFT',
      orbitActive: false,
      orbitPhase: 0,
      orbitLastTs: 0,
      orbitRaf: 0,
      trail: [],
      userTouchedControls: false,
      cachedSs01DeltaW: 0,
      ss01Measured: false,
    };

    function ensureVfFamilyLoaded() {
      if (!document.documentElement.dataset.vfActive) {
        document.documentElement.dataset.vfActive = 'true';
        document.documentElement.style.setProperty(
          '--font-vf-family',
          '"PocketGull VF", "PocketGull", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
        );
      }
      vfText.style.fontFamily = 'var(--font-vf-family)';
    }

    function measureIntrinsicAdvanceDeltaForSs01() {
      const probe = document.createElement('span');
      probe.style.position = 'fixed';
      probe.style.left = '-9999px';
      probe.style.top = '0';
      probe.style.visibility = 'hidden';
      probe.style.whiteSpace = 'nowrap';
      probe.style.fontFamily = getComputedStyle(vfText).fontFamily;
      probe.style.fontSize = getComputedStyle(vfText).fontSize;
      probe.style.fontVariationSettings = vfText.style.fontVariationSettings || "'wght' 400";
      probe.textContent = 'HMBDN 500';
      document.body.appendChild(probe);

      const baseFeats = `"calt" ${state.calt ? 1 : 0}, "tnum" ${state.tnum ? 1 : 0}`;
      probe.style.fontFeatureSettings = `${baseFeats}, "ss01" 0`;
      const wOff = probe.getBoundingClientRect().width;
      probe.style.fontFeatureSettings = `${baseFeats}, "ss01" 1`;
      const wOn = probe.getBoundingClientRect().width;
      document.body.removeChild(probe);

      return Math.abs(wOn - wOff);
    }

    function composeFeatureSettingsString() {
      const vals = readAxisValues();
      const activeSet = new Set();
      if (state.calt) activeSet.add('calt');
      if (state.tnum) activeSet.add('tnum');
      if (state.ss01) activeSet.add('ss01');
      const tokens = [
        `"calt" ${state.calt ? 1 : 0}`,
        `"tnum" ${state.tnum ? 1 : 0}`,
        `"ss01" ${state.ss01 ? 1 : 0}`,
      ];
      if (vals.SMRN >= 0.5) {
        tokens.push('"zero" 1', '"cv08" 1', '"cv05" 1', '"cv11" 1', '"ss02" 1');
        for (const t of ['zero', 'cv08', 'cv05', 'cv11', 'ss02']) activeSet.add(t);
      }
      if (vals.HLNG >= 0.5) {
        tokens.push('"ss07" 1', '"cv09" 1', '"cv10" 1');
        for (const t of ['ss07', 'cv09', 'cv10']) activeSet.add(t);
      }
      window.PocketGullActiveFeatures = activeSet;
      return tokens.join(', ');
    }

    function updateFull16AxisBanner(vals) {
      const topBanner = document.getElementById('vf-playground-readout');
      if (!topBanner) return;
      const canonStr = `'wght' ${vals.wght}, 'wdth' ${vals.wdth}, 'slnt' ${vals.slnt}, 'opsz' ${vals.opsz}`;
      const nonDefaultExtras = [];
      for (const id of ['SOFT', 'HLNG', 'APTR', 'SMRN', 'THRM', 'BION', 'GRAV', 'BOUM', 'CHIS', 'NUQT', 'INUK', 'BRLS']) {
        const defVal = id === 'BRLS' ? 78 : 0;
        if (Math.abs((vals[id] || 0) - defVal) > 0.001) {
          nonDefaultExtras.push(`'${id}' ${vals[id]}`);
        }
      }
      const fvsFull = buildVariationString();

      topBanner.replaceChildren();
      topBanner.appendChild(document.createTextNode('Active 16-Axis Engine: '));
      const strongCanon = document.createElement('strong');
      strongCanon.style.color = 'var(--cyan)';
      strongCanon.textContent = canonStr;
      topBanner.appendChild(strongCanon);

      if (nonDefaultExtras.length > 0) {
        topBanner.appendChild(document.createTextNode(' | '));
        const spanExtra = document.createElement('span');
        spanExtra.style.color = '#fbbf24';
        spanExtra.textContent = nonDefaultExtras.join(', ');
        topBanner.appendChild(spanExtra);
      }

      topBanner.appendChild(document.createElement('br'));
      const codeEl = document.createElement('code');
      codeEl.style.fontSize = '10px';
      codeEl.style.color = 'var(--text-muted)';
      codeEl.textContent = `font-variation-settings: ${fvsFull}`;
      topBanner.appendChild(codeEl);
    }

    function refreshBinaryInspectorIfOpen() {
      const upmDetails = document.getElementById('upmInspectorDetails');
      if (upmDetails && upmDetails.open) {
        upmDetails.dispatchEvent(new Event('toggle'));
      }
    }

    function applyState() {
      ensureVfFamilyLoaded();

      btnCalt.setAttribute('aria-pressed', state.calt ? 'true' : 'false');
      btnTnum.setAttribute('aria-pressed', state.tnum ? 'true' : 'false');
      btnSs01.setAttribute('aria-pressed', state.ss01 ? 'true' : 'false');
      btnBase.setAttribute('aria-pressed', state.baseGuides ? 'true' : 'false');

      const ffs = composeFeatureSettingsString();
      vfText.style.fontFeatureSettings = ffs;
      vfText.style.fontWeight = '400';
      vfText.style.fontStretch = '100%';
      vfText.style.fontStyle = 'normal';

      const vals = readAxisValues();
      updateFull16AxisBanner(vals);
      applyBionicWordFixation(vfText, vals.BION || 0, vals.wght || 400, vals.HLNG || 0);

      if (state.baseGuides) {
        vfText.classList.add('pg-base-guides-active');
      } else {
        vfText.classList.remove('pg-base-guides-active');
      }

      const curHeight = vfText.getBoundingClientRect().height;
      if (state.baselineBoxHeight === null && curHeight > 0) {
        state.baselineBoxHeight = curHeight;
      }
      const clsDelta =
        state.baselineBoxHeight !== null && curHeight > 0
          ? Math.abs(curHeight - state.baselineBoxHeight)
          : 0;

      if (!state.ss01Measured) {
        state.cachedSs01DeltaW = measureIntrinsicAdvanceDeltaForSs01();
        state.ss01Measured = true;
      }
      const ss01DeltaW = state.cachedSs01DeltaW;
      const shortFfs = `"calt" ${state.calt ? 1 : 0}, "tnum" ${state.tnum ? 1 : 0}, "ss01" ${state.ss01 ? 1 : 0}`;
      const baseNote = state.baseGuides
        ? ' • BASE v1.0 [hang 750 | math 268 | romn 0]'
        : '';
      readout.textContent =
        `font-feature-settings: ${shortFfs} • ss01 Δw: ${ss01DeltaW.toFixed(2)}px • MVAR Δline: ${clsDelta.toFixed(2)}px${baseNote}`;

      drawKinematicMatrix();
    }

    // --- 240-Pair Orthogonal X x Y Kinematic Design-Space Matrix ---
    const padCanvas = document.getElementById('vfKinematicPad');
    const orbitBtn = document.getElementById('vfOrbitToggleBtn');
    const matrixReadout = document.getElementById('vfMatrixCoordReadout');
    const selectX = document.getElementById('vfMatrixSelectX');
    const selectY = document.getElementById('vfMatrixSelectY');
    const lensBtns = Array.from(document.querySelectorAll('.vf-matrix-lens-btn'));

    function setSliderProgrammatically(sliderId, val) {
      const sl = document.getElementById(sliderId);
      if (!sl) return;
      sl.value = String(val);
      sl.dispatchEvent(new Event('input', { bubbles: true }));
    }

    function syncMatchingLensHighlight() {
      let matchedLens = null;
      for (const [k, l] of Object.entries(MATRIX_LENSES)) {
        if (l.x === state.xAxisKey && l.y === state.yAxisKey) {
          matchedLens = k;
          break;
        }
      }
      state.lensKey = matchedLens;
      for (const b of lensBtns) {
        b.setAttribute('aria-pressed', b.getAttribute('data-lens') === matchedLens ? 'true' : 'false');
      }
      if (selectX) selectX.value = state.xAxisKey;
      if (selectY) selectY.value = state.yAxisKey;
    }

    function prepareLensCompanionContext(lensKey) {
      const vals = readAxisValues();
      internalOrbitTick = true;
      if (lensKey === 'geararts' && (vals.wght || 400) < 550) {
        // Give Chisel & Felt Cushion rich marker stroke mass so 0..45 deg & cushion shine
        setSliderProgrammatically('slider-wght', 650);
      } else if (lensKey === 'optics') {
        setSliderProgrammatically('slider-wght', 600);
      }
      internalOrbitTick = false;
    }

    function drawKinematicMatrix() {
      if (!padCanvas) return;
      const ctx = padCanvas.getContext('2d');
      if (!ctx) return;

      const w = padCanvas.width;
      const h = padCanvas.height;
      const padL = 42;
      const padR = 14;
      const padT = 16;
      const padB = 24;
      const pw = w - padL - padR;
      const ph = h - padT - padB;

      ctx.clearRect(0, 0, w, h);
      ctx.fillStyle = '#040812';
      ctx.fillRect(0, 0, w, h);

      // 4x4 design-space grid
      for (let i = 0; i <= 4; i++) {
        const gx = Math.round(padL + (pw * i) / 4) + 0.5;
        const gy = Math.round(padT + (ph * i) / 4) + 0.5;
        ctx.strokeStyle = i === 2 ? 'rgba(56, 189, 248, 0.24)' : 'rgba(56, 189, 248, 0.11)';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(gx, padT);
        ctx.lineTo(gx, padT + ph);
        ctx.stroke();

        ctx.beginPath();
        ctx.moveTo(padL, gy);
        ctx.lineTo(padL + pw, gy);
        ctx.stroke();
      }

      const xCfg = AXIS_META[state.xAxisKey] || AXIS_META.CHIS;
      const yCfg = AXIS_META[state.yAxisKey] || AXIS_META.SOFT;
      const activeLens = state.lensKey ? MATRIX_LENSES[state.lensKey] : null;

      // Quadrant corner watermarks
      const qLabels = activeLens
        ? activeLens.quadrants
        : {
            tl: `Low ${xCfg.id} • High ${yCfg.id}`,
            tr: `High ${xCfg.id} • High ${yCfg.id}`,
            bl: `Low ${xCfg.id} • Low ${yCfg.id}`,
            br: `High ${xCfg.id} • Low ${yCfg.id}`,
          };
      ctx.font = '9.5px "PocketGull Mono", monospace';
      ctx.fillStyle = 'rgba(148, 163, 184, 0.42)';
      ctx.textAlign = 'left';
      ctx.fillText(qLabels.tl, padL + 6, padT + 13);
      ctx.fillText(qLabels.bl, padL + 6, padT + ph - 6);
      ctx.textAlign = 'right';
      ctx.fillText(qLabels.tr, padL + pw - 6, padT + 13);
      ctx.fillText(qLabels.br, padL + pw - 6, padT + ph - 6);
      ctx.textAlign = 'left';

      const vals = readAxisValues();
      const curX = Math.max(xCfg.min, Math.min(xCfg.max, vals[xCfg.id] ?? xCfg.def));
      const curY = Math.max(yCfg.min, Math.min(yCfg.max, vals[yCfg.id] ?? yCfg.def));

      const nx = (curX - xCfg.min) / (xCfg.max - xCfg.min || 1);
      const ny = (curY - yCfg.min) / (yCfg.max - yCfg.min || 1);
      const cx = padL + nx * pw;
      const cy = padT + (1 - ny) * ph;

      state.trail.push({ x: cx, y: cy });
      if (state.trail.length > 36) state.trail.shift();

      if (state.trail.length > 1) {
        for (let i = 1; i < state.trail.length; i++) {
          const alpha = (i / state.trail.length) * 0.55;
          ctx.strokeStyle = `rgba(52, 211, 153, ${alpha.toFixed(3)})`;
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.moveTo(state.trail[i - 1].x, state.trail[i - 1].y);
          ctx.lineTo(state.trail[i].x, state.trail[i].y);
          ctx.stroke();
        }
      }

      // Crosshair hairlines
      ctx.strokeStyle = 'rgba(251, 191, 36, 0.45)';
      ctx.setLineDash([3, 3]);
      ctx.beginPath();
      ctx.moveTo(cx, padT);
      ctx.lineTo(cx, padT + ph);
      ctx.moveTo(padL, cy);
      ctx.lineTo(padL + pw, cy);
      ctx.stroke();
      ctx.setLineDash([]);

      // Reticle glow + dot
      ctx.fillStyle = state.orbitActive ? 'rgba(52, 211, 153, 0.26)' : 'rgba(56, 189, 248, 0.26)';
      ctx.beginPath();
      ctx.arc(cx, cy, 10, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = state.orbitActive ? '#34d399' : '#38bdf8';
      ctx.beginPath();
      ctx.arc(cx, cy, 4.5, 0, Math.PI * 2);
      ctx.fill();

      // X & Y axis tick labels
      ctx.font = '10px "PocketGull Mono", monospace';
      ctx.fillStyle = '#38bdf8';
      ctx.textAlign = 'center';
      ctx.fillText(`${xCfg.id} (${xCfg.label}) →`, padL + pw * 0.5, h - 7);
      ctx.fillStyle = '#64748b';
      ctx.textAlign = 'left';
      ctx.fillText(formatAxisVal(xCfg, xCfg.min), padL, h - 7);
      ctx.textAlign = 'right';
      ctx.fillText(formatAxisVal(xCfg, xCfg.max), padL + pw, h - 7);

      ctx.textAlign = 'left';
      ctx.fillStyle = '#fbbf24';
      ctx.fillText(yCfg.id, 4, padT + 9);
      ctx.fillStyle = '#64748b';
      ctx.fillText(formatAxisVal(yCfg, yCfg.max), 4, padT + 22);
      ctx.fillText(formatAxisVal(yCfg, yCfg.min), 4, padT + ph);

      if (matrixReadout) {
        const lensTitle = activeLens ? activeLens.title : `Custom Pair (${xCfg.id} × ${yCfg.id})`;
        const modeTxt = state.orbitActive
          ? 'Harmonic Lissajous Orbit Active (touch any control to pause)'
          : 'Interactive Manual Scrub';
        matrixReadout.textContent =
          `${lensTitle} [X: ${xCfg.id} ${formatAxisVal(xCfg, curX)} • Y: ${yCfg.id} ${formatAxisVal(yCfg, curY)}] • ${modeTxt}`;
      }
    }

    function applyXYCoordinatesNormalized(nx, ny) {
      const xCfg = AXIS_META[state.xAxisKey] || AXIS_META.CHIS;
      const yCfg = AXIS_META[state.yAxisKey] || AXIS_META.SOFT;
      const xVal = quantizeAxisVal(xCfg, xCfg.min + nx * (xCfg.max - xCfg.min));
      const yVal = quantizeAxisVal(yCfg, yCfg.min + ny * (yCfg.max - yCfg.min));

      internalOrbitTick = true;
      setSliderProgrammatically(xCfg.sliderId, xVal);
      setSliderProgrammatically(yCfg.sliderId, yVal);
      if (state.lensKey === 'optics') {
        // Couple aperture dilation gently with thermal bleed inset on Clinical Optics lens
        setSliderProgrammatically('slider-APTR', quantizeAxisVal(AXIS_META.APTR, ny * 0.85));
      }
      internalOrbitTick = false;
    }

    function stopOrbit(reasonText) {
      if (!state.orbitActive) return;
      state.orbitActive = false;
      if (state.orbitRaf) {
        cancelAnimationFrame(state.orbitRaf);
        state.orbitRaf = 0;
      }
      if (orbitBtn) {
        orbitBtn.setAttribute('aria-pressed', 'false');
        orbitBtn.textContent = '▶ Live Kinematic Orbit';
      }
      drawKinematicMatrix();
      if (reasonText && matrixReadout) {
        const vals = readAxisValues();
        const xCfg = AXIS_META[state.xAxisKey] || AXIS_META.CHIS;
        const yCfg = AXIS_META[state.yAxisKey] || AXIS_META.SOFT;
        const activeLens = state.lensKey ? MATRIX_LENSES[state.lensKey] : null;
        const lensTitle = activeLens ? activeLens.title : `Custom Pair (${xCfg.id} × ${yCfg.id})`;
        matrixReadout.textContent =
          `${lensTitle} [X: ${xCfg.id} ${formatAxisVal(xCfg, vals[xCfg.id] ?? xCfg.def)} • Y: ${yCfg.id} ${formatAxisVal(yCfg, vals[yCfg.id] ?? yCfg.def)}] • ${reasonText}`;
      }
    }

    let internalOrbitTick = false;

    function tickOrbit(ts) {
      if (!state.orbitActive) return;
      if (!state.orbitLastTs) state.orbitLastTs = ts;
      const dt = Math.min(0.05, (ts - state.orbitLastTs) / 1000);
      state.orbitLastTs = ts;
      state.orbitPhase += dt * 0.85;

      const nx = 0.5 + 0.44 * Math.sin(state.orbitPhase);
      const ny = 0.5 + 0.44 * Math.sin(state.orbitPhase * 1.5 + 0.7);
      applyXYCoordinatesNormalized(nx, ny);

      state.orbitRaf = requestAnimationFrame(tickOrbit);
    }

    function startOrbit() {
      if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        return;
      }
      if (state.orbitActive) return;
      if (state.lensKey) prepareLensCompanionContext(state.lensKey);
      state.orbitActive = true;
      state.orbitLastTs = 0;
      if (orbitBtn) {
        orbitBtn.setAttribute('aria-pressed', 'true');
        orbitBtn.textContent = '⏸ Pause Kinematic Orbit';
      }
      state.orbitRaf = requestAnimationFrame(tickOrbit);
    }

    if (orbitBtn) {
      orbitBtn.addEventListener('click', () => {
        state.userTouchedControls = true;
        if (state.orbitActive) {
          stopOrbit('Orbit Paused');
        } else {
          startOrbit();
        }
      });
    }

    function resetPreviousMatrixAxes(prevX, prevY, nextX, nextY) {
      internalOrbitTick = true;
      for (const prevId of [prevX, prevY]) {
        if (prevId && prevId !== nextX && prevId !== nextY && prevId !== 'wght' && prevId !== 'opsz') {
          const cfg = AXIS_META[prevId];
          if (cfg) setSliderProgrammatically(cfg.sliderId, cfg.def);
        }
      }
      internalOrbitTick = false;
    }

    for (const btn of lensBtns) {
      btn.addEventListener('click', () => {
        const key = btn.getAttribute('data-lens');
        const lens = key ? MATRIX_LENSES[key] : null;
        if (!lens) return;
        resetPreviousMatrixAxes(state.xAxisKey, state.yAxisKey, lens.x, lens.y);
        state.xAxisKey = lens.x;
        state.yAxisKey = lens.y;
        state.trail = [];
        syncMatchingLensHighlight();
        prepareLensCompanionContext(key);
        drawKinematicMatrix();
      });
    }

    if (selectX) {
      selectX.addEventListener('change', () => {
        const chosenX = selectX.value;
        if (!AXIS_META[chosenX]) return;
        const prevX = state.xAxisKey;
        if (chosenX === state.yAxisKey) {
          state.yAxisKey = prevX;
        }
        state.xAxisKey = chosenX;
        state.trail = [];
        syncMatchingLensHighlight();
        drawKinematicMatrix();
      });
    }

    if (selectY) {
      selectY.addEventListener('change', () => {
        const chosenY = selectY.value;
        if (!AXIS_META[chosenY]) return;
        const prevY = state.yAxisKey;
        if (chosenY === state.xAxisKey) {
          state.xAxisKey = prevY;
        }
        state.yAxisKey = chosenY;
        state.trail = [];
        syncMatchingLensHighlight();
        drawKinematicMatrix();
      });
    }

    if (padCanvas) {
      let dragging = false;
      const scrubAtEvent = (e) => {
        const rect = padCanvas.getBoundingClientRect();
        const sx = padCanvas.width / (rect.width || padCanvas.width);
        const sy = padCanvas.height / (rect.height || padCanvas.height);
        const px = (e.clientX - rect.left) * sx;
        const py = (e.clientY - rect.top) * sy;

        const padL = 42;
        const padR = 14;
        const padT = 16;
        const padB = 24;
        const pw = padCanvas.width - padL - padR;
        const ph = padCanvas.height - padT - padB;

        const nx = Math.max(0, Math.min(1, (px - padL) / pw));
        const ny = Math.max(0, Math.min(1, 1 - (py - padT) / ph));
        applyXYCoordinatesNormalized(nx, ny);
      };

      padCanvas.addEventListener('pointerdown', (e) => {
        state.userTouchedControls = true;
        stopOrbit('Manual Matrix Scrub');
        if (state.lensKey) prepareLensCompanionContext(state.lensKey);
        dragging = true;
        padCanvas.setPointerCapture(e.pointerId);
        scrubAtEvent(e);
      });
      padCanvas.addEventListener('pointermove', (e) => {
        if (!dragging) return;
        scrubAtEvent(e);
      });
      const endDrag = () => {
        dragging = false;
      };
      padCanvas.addEventListener('pointerup', endDrag);
      padCanvas.addEventListener('pointercancel', endDrag);
    }

    const variableSection = document.getElementById('variable');
    const isAutomatedWebdriver = Boolean(navigator.webdriver);
    const reducedMotion = Boolean(
      window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches
    );
    if (variableSection && 'IntersectionObserver' in window && !isAutomatedWebdriver && !reducedMotion) {
      const obs = new IntersectionObserver(
        (entries) => {
          for (const entry of entries) {
            if (entry.isIntersecting && !state.userTouchedControls) {
              startOrbit();
            } else if (!entry.isIntersecting && state.orbitActive && !state.userTouchedControls) {
              stopOrbit('Idle offscreen');
            }
          }
        },
        { threshold: 0.25 }
      );
      obs.observe(variableSection);
    }

    btnCalt.addEventListener('click', () => {
      state.calt = !state.calt;
      applyState();
      refreshBinaryInspectorIfOpen();
    });
    btnTnum.addEventListener('click', () => {
      state.tnum = !state.tnum;
      applyState();
      refreshBinaryInspectorIfOpen();
    });
    btnSs01.addEventListener('click', () => {
      state.ss01 = !state.ss01;
      state.ss01Measured = false;
      applyState();
      refreshBinaryInspectorIfOpen();
    });
    btnBase.addEventListener('click', () => {
      state.baseGuides = !state.baseGuides;
      if (state.baseGuides) {
        state.savedTextBeforeBase = vfText.dataset.rawText || vfText.textContent;
        vfText.dataset.rawText = MULTISCRIPT_BASE_SAMPLE;
        vfText.textContent = MULTISCRIPT_BASE_SAMPLE;
        state.baselineBoxHeight = null;
      } else if (
        state.savedTextBeforeBase !== null &&
        (vfText.dataset.rawText === MULTISCRIPT_BASE_SAMPLE || vfText.textContent === MULTISCRIPT_BASE_SAMPLE)
      ) {
        vfText.dataset.rawText = state.savedTextBeforeBase;
        vfText.textContent = state.savedTextBeforeBase;
        state.savedTextBeforeBase = null;
        state.baselineBoxHeight = null;
      }
      applyState();
    });

    for (const axisId of ALL_AXIS_IDS) {
      const sl = document.getElementById(AXIS_META[axisId].sliderId);
      if (sl) {
        sl.addEventListener('input', () => {
          if (axisId === 'opsz') state.baselineBoxHeight = null;
          if (!internalOrbitTick) {
            state.userTouchedControls = true;
            stopOrbit('Manual Slider Control');
          }
          applyState();
        });
      }
    }

    document.querySelectorAll('#vfPresetControls .preset-pill').forEach((pill) => {
      pill.addEventListener('click', () => {
        state.userTouchedControls = true;
        stopOrbit('Preset Selected');
        setTimeout(() => {
          vfText.dataset.rawText = (vfText.textContent || '').trim();
          applyState();
        }, 0);
      });
    });

    vfText.addEventListener('focus', () => {
      state.userTouchedControls = true;
      stopOrbit('Editing Specimen');
      if (vfText.dataset.rawText && vfText.querySelector('.pg-bion-head')) {
        vfText.textContent = vfText.dataset.rawText;
      }
    });

    vfText.addEventListener('input', () => {
      vfText.dataset.rawText = vfText.textContent || '';
      state.baselineBoxHeight = vfText.getBoundingClientRect().height;
    });

    vfText.addEventListener('blur', () => {
      vfText.dataset.rawText = (vfText.textContent || '').trim();
      applyState();
    });

    const origSetVfSample = window.setVfSample;
    if (typeof origSetVfSample === 'function') {
      window.setVfSample = function (type) {
        if (type === 'ismp') {
          state.userTouchedControls = true;
          stopOrbit('ISMP Dosage Specimen');
          const ismpSample =
            'Amoxicillin 500 mg • STAT 10 mcg • Morphine 0.5 mg • 0 vs O • l vs 1 vs I • 2 vs Z';
          vfText.dataset.rawText = ismpSample;
          vfText.textContent = ismpSample;
          internalOrbitTick = true;
          setSliderProgrammatically('slider-APTR', 0.8);
          setSliderProgrammatically('slider-SMRN', 1.0);
          internalOrbitTick = false;
          applyState();
          refreshBinaryInspectorIfOpen();
          return;
        }
        origSetVfSample.call(this, type);
        setTimeout(() => {
          vfText.dataset.rawText = (vfText.textContent || '').trim();
          applyState();
          refreshBinaryInspectorIfOpen();
        }, 0);
      };
    }

    syncMatchingLensHighlight();
    applyState();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initVfOpentypeControls);
  } else {
    initVfOpentypeControls();
  }
})();
