(function () {
  "use strict";

  const GLYPHS = {
    A: [[[0.08, 1], [0.5, 0.04], [0.92, 1]], [[0.24, 0.66], [0.76, 0.66]]],
    B: [[[0.14, 1], [0.14, 0.04], [0.62, 0.04], [0.82, 0.14], [0.82, 0.38], [0.62, 0.48], [0.14, 0.48]], [[0.62, 0.48], [0.86, 0.6], [0.86, 0.88], [0.64, 1], [0.14, 1]]],
    C: [[[0.88, 0.22], [0.68, 0.04], [0.34, 0.04], [0.12, 0.26], [0.12, 0.74], [0.34, 0.98], [0.68, 0.98], [0.88, 0.8]]],
    D: [[[0.14, 0.04], [0.14, 1], [0.56, 1], [0.84, 0.8], [0.84, 0.24], [0.56, 0.04], [0.14, 0.04]]],
    E: [[[0.84, 0.04], [0.14, 0.04], [0.14, 1], [0.86, 1]], [[0.14, 0.5], [0.7, 0.5]]],
    F: [[[0.84, 0.04], [0.14, 0.04], [0.14, 1]], [[0.14, 0.5], [0.7, 0.5]]],
    G: [[[0.88, 0.22], [0.68, 0.04], [0.34, 0.04], [0.12, 0.26], [0.12, 0.76], [0.34, 0.98], [0.7, 0.98], [0.88, 0.78], [0.88, 0.54], [0.56, 0.54]]],
    H: [[[0.14, 0.04], [0.14, 1]], [[0.86, 0.04], [0.86, 1]], [[0.14, 0.5], [0.86, 0.5]]],
    I: [[[0.26, 0.04], [0.74, 0.04]], [[0.5, 0.04], [0.5, 1]], [[0.26, 1], [0.74, 1]]],
    J: [[[0.78, 0.04], [0.78, 0.78], [0.6, 0.98], [0.34, 0.98], [0.16, 0.8]]],
    K: [[[0.14, 0.04], [0.14, 1]], [[0.86, 0.04], [0.14, 0.54], [0.88, 1]]],
    L: [[[0.16, 0.04], [0.16, 1], [0.86, 1]]],
    M: [[[0.08, 1], [0.08, 0.04], [0.5, 0.62], [0.92, 0.04], [0.92, 1]]],
    N: [[[0.14, 1], [0.14, 0.04], [0.86, 1], [0.86, 0.04]]],
    O: [[[0.5, 0.04], [0.84, 0.22], [0.84, 0.8], [0.5, 0.98], [0.16, 0.8], [0.16, 0.22], [0.5, 0.04]]],
    P: [[[0.14, 1], [0.14, 0.04], [0.66, 0.04], [0.86, 0.18], [0.86, 0.42], [0.66, 0.56], [0.14, 0.56]]],
    Q: [[[0.5, 0.04], [0.84, 0.22], [0.84, 0.8], [0.5, 0.98], [0.16, 0.8], [0.16, 0.22], [0.5, 0.04]], [[0.58, 0.72], [0.92, 1.04]]],
    R: [[[0.14, 1], [0.14, 0.04], [0.64, 0.04], [0.84, 0.16], [0.84, 0.4], [0.64, 0.52], [0.14, 0.52]], [[0.48, 0.52], [0.88, 1]]],
    S: [[[0.84, 0.18], [0.64, 0.04], [0.34, 0.04], [0.14, 0.18], [0.14, 0.36], [0.36, 0.48], [0.66, 0.56], [0.86, 0.7], [0.86, 0.86], [0.64, 0.98], [0.32, 0.98], [0.14, 0.84]]],
    T: [[[0.08, 0.04], [0.92, 0.04]], [[0.5, 0.04], [0.5, 1]]],
    U: [[[0.14, 0.04], [0.14, 0.74], [0.34, 0.98], [0.66, 0.98], [0.86, 0.74], [0.86, 0.04]]],
    V: [[[0.1, 0.04], [0.5, 1], [0.9, 0.04]]],
    W: [[[0.06, 0.04], [0.26, 1], [0.5, 0.46], [0.74, 1], [0.94, 0.04]]],
    X: [[[0.12, 0.04], [0.88, 1]], [[0.88, 0.04], [0.12, 1]]],
    Y: [[[0.1, 0.04], [0.5, 0.5], [0.9, 0.04]], [[0.5, 0.5], [0.5, 1]]],
    Z: [[[0.12, 0.04], [0.88, 0.04], [0.12, 1], [0.88, 1]]],
    "0": [[[0.5, 0.04], [0.82, 0.2], [0.82, 0.82], [0.5, 0.98], [0.18, 0.82], [0.18, 0.2], [0.5, 0.04]], [[0.24, 0.78], [0.76, 0.24]]],
    "1": [[[0.3, 0.22], [0.54, 0.04], [0.54, 1]], [[0.28, 1], [0.78, 1]]],
    "2": [[[0.16, 0.24], [0.36, 0.04], [0.68, 0.04], [0.86, 0.22], [0.86, 0.42], [0.14, 1], [0.88, 1]]],
    "3": [[[0.18, 0.16], [0.42, 0.04], [0.72, 0.04], [0.84, 0.22], [0.72, 0.46], [0.44, 0.48]], [[0.72, 0.48], [0.88, 0.68], [0.74, 0.98], [0.38, 0.98], [0.16, 0.84]]],
    "4": [[[0.7, 1], [0.7, 0.04], [0.12, 0.68], [0.9, 0.68]]],
    "5": [[[0.82, 0.04], [0.2, 0.04], [0.16, 0.46], [0.64, 0.44], [0.86, 0.62], [0.86, 0.84], [0.64, 0.98], [0.28, 0.98], [0.14, 0.84]]],
    "6": [[[0.8, 0.14], [0.58, 0.04], [0.32, 0.08], [0.14, 0.36], [0.14, 0.78], [0.36, 0.98], [0.68, 0.98], [0.86, 0.78], [0.86, 0.58], [0.64, 0.46], [0.16, 0.46]]],
    "7": [[[0.14, 0.04], [0.86, 0.04], [0.38, 1]]],
    "8": [[[0.5, 0.48], [0.22, 0.34], [0.22, 0.14], [0.5, 0.04], [0.78, 0.14], [0.78, 0.34], [0.5, 0.48], [0.16, 0.66], [0.16, 0.86], [0.5, 0.98], [0.84, 0.86], [0.84, 0.66], [0.5, 0.48]]],
    "9": [[[0.84, 0.46], [0.36, 0.5], [0.14, 0.36], [0.14, 0.18], [0.38, 0.04], [0.68, 0.04], [0.86, 0.22], [0.86, 0.7], [0.62, 0.98], [0.32, 0.98], [0.18, 0.86]]],
    "!": [[[0.5, 0.04], [0.5, 0.68]], [[0.5, 0.92], [0.5, 1]]],
    "?": [[[0.18, 0.22], [0.38, 0.04], [0.68, 0.04], [0.84, 0.22], [0.84, 0.38], [0.52, 0.56], [0.52, 0.72]], [[0.52, 0.92], [0.52, 1]]],
    "&": [[[0.86, 0.98], [0.2, 0.34], [0.2, 0.14], [0.46, 0.04], [0.68, 0.18], [0.62, 0.38], [0.14, 0.72], [0.2, 0.92], [0.48, 0.98], [0.86, 0.62]]]
  };

  const PALETTES = [
    { id: "terracotta", label: "Terracotta Hearth", bg: "#151412", cord: "#244c36", labelFg: "#e7ded1", labelMuted: "#a89c8e", divider: "#3e322c", grid: "#29231f", light: false, colors: ["#d9825b", "#c96844", "#e2b574", "#72a37d", "#efe3ce"] },
    { id: "multi", label: "Vintage Multi", bg: "#151412", cord: "#225a35", labelFg: "#e7ded1", labelMuted: "#a89c8e", divider: "#3a352d", grid: "#24211e", light: false, colors: ["#ffb347", "#ff5c66", "#3fb950", "#58a6ff", "#fff1cf"] },
    { id: "tungsten", label: "Warm Tungsten", bg: "#151412", cord: "#225a35", labelFg: "#e7ded1", labelMuted: "#a89c8e", divider: "#3a352d", grid: "#24211e", light: false, colors: ["#efe3ce", "#e2b574", "#d9a05b", "#e8cf9a", "#c98b3e"] },
    { id: "nordic", label: "Nordic Pine", bg: "#151412", cord: "#214b34", labelFg: "#e7ded1", labelMuted: "#a89c8e", divider: "#323833", grid: "#202622", light: false, colors: ["#6fa07a", "#e2b574", "#efe3ce", "#4a875a", "#d6ad5c"] },
    { id: "baryta", label: "Baryta & Terracotta", bg: "#f6f2eb", cord: "#1e4432", labelFg: "#1e3d2f", labelMuted: "#6c5f52", divider: "#c8b8a4", grid: "#e2d8ca", light: true, colors: ["#c96844", "#a94b38", "#3d7a56", "#4b7596", "#c99646"] }
  ];

  const ALPHABET_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789".split("");
  const reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const canvas = document.getElementById("lightsCanvas");
  const ctx = canvas.getContext("2d");
  const alphaCanvas = document.getElementById("alphabetCanvas");
  const alphaCtx = alphaCanvas.getContext("2d");

  const modeBtns = {
    split: document.getElementById("modeSplit"),
    tangled: document.getElementById("modeTangled"),
    untangled: document.getElementById("modeUntangled")
  };
  const slider = document.getElementById("untangleSlider");
  const readout = document.getElementById("untangleReadout");
  const pullBtn = document.getElementById("pullTautBtn");
  const paletteBtn = document.getElementById("paletteBtn");
  const wordInput = document.getElementById("wordInput");
  const copyCardBtn = document.getElementById("copyCardBtn");
  const copyBtn = document.getElementById("copyLinkBtn");
  const printCardBtn = document.getElementById("printCardBtn");
  const saveBtn = document.getElementById("savePngBtn");
  const soundBtn = document.getElementById("soundBtn");
  const crimpShuntBtn = document.getElementById("crimpShuntBtn");
  const fixBulbsBtn = document.getElementById("fixBulbsBtn");
  const cardRevealBar = document.getElementById("cardRevealBar");
  const cardFromNote = document.getElementById("cardFromNote");
  const cardUntangleBtn = document.getElementById("cardUntangleBtn");
  const statusNote = document.getElementById("statusNote");
  const fontTestInput = document.getElementById("fontTestInput");
  const otfTesterNote = document.getElementById("otfTesterNote");
  const fmColor = document.getElementById("fmColor");
  const fmTerracotta = document.getElementById("fmTerracotta");
  const fmLumen = document.getElementById("fmLumen");
  const fmVf = document.getElementById("fmVf");
  const fmUntangled = document.getElementById("fmUntangled");
  const fmTangled = document.getElementById("fmTangled");
  const vfAxisRow = document.getElementById("vfAxisRow");
  const vfTnglSlider = document.getElementById("vfTnglSlider");
  const vfTnglReadout = document.getElementById("vfTnglReadout");
  const vfCssReadout = document.getElementById("vfCssReadout");
  const lumenFeatureRow = document.getElementById("lumenFeatureRow");
  const lumenPaperBtn = document.getElementById("lumenPaperBtn");
  const lumenSsBtns = Array.prototype.slice.call(document.querySelectorAll("[data-lumen-ss]"));

  const params = new URLSearchParams(window.location.search);
  const urlWord = params.get("word");
  if (urlWord) {
    wordInput.value = urlWord.toUpperCase().replace(/[^A-Z0-9!?& ]/g, "").slice(0, 14) || "MERRY";
  }
  if (fontTestInput && urlWord) {
    fontTestInput.value = wordInput.value;
  }

  let paletteIdx = 0;
  const urlPalette = params.get("palette");
  if (urlPalette) {
    const found = PALETTES.findIndex((p) => p.id === urlPalette.toLowerCase());
    if (found >= 0) paletteIdx = found;
  }

  const isCardMode = params.get("card") === "1";
  const fromParam = (params.get("from") || "").toUpperCase().replace(/[^A-Z0-9 .&-]/g, "").slice(0, 24);
  let mode = isCardMode ? "tangled" : "split";
  let untanglePct = isCardMode ? 6 : 12;
  let animTime = 0;
  let springAnim = null;
  let alphaHitCells = [];
  let soundOn = true;
  let audioCtx = null;
  const looseBulbs = new Set();
  const kintsugiShunts = new Set();
  const brokenChars = new Set();
  let stageHitBulbs = [];
  let activeLumenSs = "";
  let lumenBaryta = false;

  if (isCardMode) {
    document.body.classList.add("is-card-mode");
    if (cardRevealBar) cardRevealBar.classList.remove("hidden");
    if (cardFromNote) {
      cardFromNote.textContent = fromParam
        ? "A HOLIDAY LIGHT CARD FROM " + fromParam
        : "DRAG OR TAP TO UNTANGLE YOUR CARD";
    }
  }

  function playVintageClick(isTightening) {
    if (!soundOn) return;
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!audioCtx) audioCtx = new AC();
      if (audioCtx.state === "suspended") audioCtx.resume();
      const now = audioCtx.currentTime;
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = "triangle";
      osc.frequency.setValueAtTime(isTightening ? 1680 : 1120, now);
      osc.frequency.exponentialRampToValueAtTime(isTightening ? 620 : 280, now + 0.045);
      gain.gain.setValueAtTime(0.09, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.05);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start(now);
      osc.stop(now + 0.055);
    } catch (e) {
      // AudioContext unavailable
    }
  }

  function rebuildBrokenChars() {
    brokenChars.clear();
    looseBulbs.forEach((key) => {
      const parts = key.split(":");
      brokenChars.add(parts[0] + ":" + parts[1]);
    });
    if (crimpShuntBtn) {
      crimpShuntBtn.classList.toggle("hidden", looseBulbs.size === 0);
      crimpShuntBtn.textContent = looseBulbs.size > 0 ? "Crimp Shunt (" + looseBulbs.size + ")" : "Crimp Shunt";
    }
    if (fixBulbsBtn) {
      const total = looseBulbs.size + kintsugiShunts.size;
      fixBulbsBtn.classList.toggle("hidden", total === 0);
      fixBulbsBtn.textContent = total > 0 ? "Reset Bulbs (" + total + ")" : "Reset Bulbs";
    }
  }

  const fontModeBtns = {
    color: fmColor,
    terracotta: fmTerracotta,
    lumen: fmLumen,
    vf: fmVf,
    untangled: fmUntangled,
    tangled: fmTangled
  };

  function setFontPreviewMode(nextMode) {
    if (!fontTestInput) return;
    fontTestInput.classList.remove("is-color", "is-terracotta-print", "is-lumen", "is-baryta-paper", "is-vf", "is-untangled", "is-tangled");
    if (nextMode === "terracotta") {
      fontTestInput.classList.add("is-terracotta-print");
    } else if (nextMode === "lumen") {
      fontTestInput.classList.add("is-lumen");
      if (lumenBaryta) fontTestInput.classList.add("is-baryta-paper");
    } else {
      fontTestInput.classList.add("is-" + nextMode);
    }
    Object.keys(fontModeBtns).forEach((k) => {
      if (fontModeBtns[k]) fontModeBtns[k].classList.toggle("active", k === nextMode);
    });
    if (vfAxisRow) vfAxisRow.classList.toggle("hidden", nextMode !== "vf");
    if (lumenFeatureRow) lumenFeatureRow.classList.toggle("hidden", nextMode !== "lumen");
    if (nextMode === "vf" && vfTnglSlider) {
      const val = Number(vfTnglSlider.value);
      fontTestInput.style.fontVariationSettings = "'TNGL' " + val;
      fontTestInput.style.fontFeatureSettings = "";
    } else if (nextMode === "lumen") {
      fontTestInput.style.fontVariationSettings = "";
      fontTestInput.style.fontFeatureSettings = activeLumenSs ? '"' + activeLumenSs + '" 1' : "";
    } else {
      fontTestInput.style.fontVariationSettings = "";
      fontTestInput.style.fontFeatureSettings = "";
    }
    if (otfTesterNote) {
      if (nextMode === "terracotta") {
        otfTesterNote.textContent = "CPAL Palette #1 (Terracotta & Baryta Letterpress): 0% screen-glow halo for clean home cardstock printing.";
      } else if (nextMode === "lumen") {
        otfTesterNote.textContent = "PocketGull Lumen COLR v0: type [NOEL] or [2026] to reveal the 2-prong plug, end finial bulb & ss01-ss06 wiring styles.";
      } else {
        otfTesterNote.textContent = "Live WebFont preview: 3-palette COLRv1 (Terracotta Hearth + Baryta Print), PocketGull Lumen COLR (ss01-ss06), and Variable TNGL.";
      }
    }
  }

  if (fmColor) fmColor.addEventListener("click", () => setFontPreviewMode("color"));
  if (fmTerracotta) fmTerracotta.addEventListener("click", () => setFontPreviewMode("terracotta"));
  if (fmLumen) fmLumen.addEventListener("click", () => setFontPreviewMode("lumen"));
  if (fmVf) fmVf.addEventListener("click", () => setFontPreviewMode("vf"));
  if (fmUntangled) fmUntangled.addEventListener("click", () => setFontPreviewMode("untangled"));
  if (fmTangled) fmTangled.addEventListener("click", () => setFontPreviewMode("tangled"));
  lumenSsBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeLumenSs = btn.getAttribute("data-lumen-ss") || "";
      lumenSsBtns.forEach((b) => b.classList.toggle("active", b === btn));
      setFontPreviewMode("lumen");
    });
  });
  if (lumenPaperBtn) {
    lumenPaperBtn.addEventListener("click", () => {
      lumenBaryta = !lumenBaryta;
      lumenPaperBtn.classList.toggle("active", lumenBaryta);
      setFontPreviewMode("lumen");
    });
  }
  if (vfTnglSlider && fontTestInput) {
    vfTnglSlider.addEventListener("input", () => {
      const v = Number(vfTnglSlider.value);
      if (vfTnglReadout) vfTnglReadout.textContent = String(v);
      if (vfCssReadout) vfCssReadout.textContent = "font-variation-settings: 'TNGL' " + v + ";";
      fontTestInput.style.fontVariationSettings = "'TNGL' " + v;
    });
  }

  function activeColors() {
    return PALETTES[paletteIdx].colors;
  }

  function hash(n) {
    const s = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
    return s - Math.floor(s);
  }

  function syncUrl() {
    try {
      const next = new URL(window.location.href);
      const cleanWord = (wordInput.value || "").trim().toUpperCase();
      if (cleanWord && cleanWord !== "MERRY") {
        next.searchParams.set("word", cleanWord);
      } else {
        next.searchParams.delete("word");
      }
      if (paletteIdx > 0) {
        next.searchParams.set("palette", PALETTES[paletteIdx].id);
      } else {
        next.searchParams.delete("palette");
      }
      window.history.replaceState(null, "", next.toString());
    } catch (e) {
      // Ignore history restrictions in sandboxed viewers
    }
  }

  function syncControls() {
    Object.keys(modeBtns).forEach((k) => {
      modeBtns[k].classList.toggle("active", k === mode);
    });
    slider.value = String(Math.round(untanglePct));
    readout.textContent = Math.round(untanglePct) + "%";
    paletteBtn.textContent = "Bulbs: " + PALETTES[paletteIdx].label;
    pullBtn.textContent = untanglePct >= 98 ? "Re-Tangle" : "Pull Taut";
    if (cardUntangleBtn) {
      cardUntangleBtn.textContent = untanglePct >= 98 ? "Re-Tangle Card" : "Pull Taut to Read";
    }

    const tangleShown = Math.round(100 - untanglePct);
    if (mode === "split") {
      statusNote.textContent = "01 · TANGLED (" + tangleShown + "% knot) vs. 02 · UNTANGLED (100%)";
    } else if (mode === "tangled") {
      statusNote.textContent = "Drag right to Untangle · " + Math.round(untanglePct) + "% untangled";
    } else {
      statusNote.textContent = "02 · UNTANGLED (100%) - " + PALETTES[paletteIdx].label;
    }
  }

  function resamplePolyline(pts, step) {
    const out = [];
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i];
      const b = pts[i + 1];
      const len = Math.hypot(b.x - a.x, b.y - a.y);
      const count = Math.max(1, Math.round(len / step));
      for (let j = 0; j < count; j++) {
        const t = j / count;
        out.push({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t });
      }
    }
    out.push({ x: pts[pts.length - 1].x, y: pts[pts.length - 1].y });
    return out;
  }

  function drawBulb(targetCtx, b, radiusScale) {
    if (PALETTES[paletteIdx].light) return;
    const shimmer = reducedMotion ? 1 : 0.89 + 0.11 * Math.sin(animTime * 1.6 + b.phase);
    const r = (13.5 * radiusScale) * shimmer;
    const grad = targetCtx.createRadialGradient(b.x, b.y, 0.4, b.x, b.y, r);
    grad.addColorStop(0, b.color + "aa");
    grad.addColorStop(0.45, b.color + "33");
    grad.addColorStop(1, b.color + "00");
    targetCtx.fillStyle = grad;
    targetCtx.beginPath();
    targetCtx.arc(b.x, b.y, r, 0, Math.PI * 2);
    targetCtx.fill();
  }

  function drawBulbGlass(targetCtx, b, s) {
    targetCtx.save();
    targetCtx.translate(b.x, b.y);
    targetCtx.rotate(b.ang + Math.PI * 0.5);
    targetCtx.fillStyle = "#9c7c48";
    targetCtx.fillRect(-2 * s, -1.3 * s, 4 * s, 2.6 * s);
    targetCtx.fillStyle = b.color;
    targetCtx.beginPath();
    targetCtx.ellipse(0, -4.8 * s, 2.7 * s, 3.9 * s, 0, 0, Math.PI * 2);
    targetCtx.fill();
    // Specular glass highlight
    targetCtx.fillStyle = "rgba(255,255,255,0.55)";
    targetCtx.beginPath();
    targetCtx.ellipse(-0.9 * s, -5.6 * s, 0.55 * s, 1.15 * s, -0.25, 0, Math.PI * 2);
    targetCtx.fill();
    // Warm filament core
    targetCtx.fillStyle = "#fffdf5";
    targetCtx.beginPath();
    targetCtx.ellipse(0, -4.4 * s, 0.9 * s, 1.45 * s, 0, 0, Math.PI * 2);
    targetCtx.fill();
    targetCtx.restore();
  }

  function drawCordAndBulbs(word, boxX, boxY, boxW, boxH, tangleAmt, bandKey) {
    const pal = PALETTES[paletteIdx];
    const colors = activeColors();
    const clean = (word || "MERRY").toUpperCase().replace(/[^A-Z0-9!?& ]/g, "").trim() || "MERRY";
    const chars = clean.split("");
    const n = chars.length;

    const maxCharH = Math.min(boxH * 0.56, 118);
    const charW = Math.min(maxCharH * 0.68, ((boxW - 56) / Math.max(n, 1)) * 0.78);
    const charH = Math.min(maxCharH, charW / 0.66);
    const gap = Math.min(charW * 0.32, 26);
    const totalW = n * charW + (n - 1) * gap;
    const startX = boxX + (boxW - totalW) * 0.5;
    const startY = boxY + (boxH - charH) * 0.5 + 10;

    const strokesWorld = [];
    let seedIdx = 1;
    let prevEnd = null;

    chars.forEach((ch, ci) => {
      const cx = startX + ci * (charW + gap);
      const cy = startY;
      if (ch === " ") {
        prevEnd = null;
        return;
      }
      const glyph = GLYPHS[ch] || GLYPHS["O"];

      glyph.forEach((rawStroke, si) => {
        const pts = rawStroke.map(([px, py]) => ({ x: cx + px * charW, y: cy + py * charH }));
        const dense = resamplePolyline(pts, 4.5);

        if (prevEnd && (si > 0 || tangleAmt > 0.04)) {
          const first = dense[0];
          const jumper = [];
          const jSteps = 10;
          const sag = tangleAmt > 0.04 ? (14 + hash(ci * 17 + si) * 30) * tangleAmt : 8;
          for (let k = 0; k <= jSteps; k++) {
            const t = k / jSteps;
            jumper.push({
              x: prevEnd.x + (first.x - prevEnd.x) * t,
              y: prevEnd.y + (first.y - prevEnd.y) * t + Math.sin(t * Math.PI) * sag
            });
          }
          strokesWorld.push({ pts: jumper, isJumper: true, seed: seedIdx++, charIdx: ci });
        }

        strokesWorld.push({ pts: dense, isJumper: false, seed: seedIdx++, charIdx: ci });
        prevEnd = dense[dense.length - 1];
      });
    });

    function warpPoint(p, seed, idx) {
      if (tangleAmt <= 0.001) return p;
      const centerX = boxX + boxW * 0.5;
      const centerY = boxY + boxH * 0.5 + 10;
      const phase = seed * 1.9 + idx * 0.42;
      const coil = Math.sin(phase) * (22 + hash(seed) * 20) * tangleAmt;
      const loopY = Math.cos(phase * 0.85 + seed * 0.7) * (18 + hash(seed + 11) * 18) * tangleAmt;
      const snagX = Math.sin(idx * 0.9 + seed * 3.1) * 11 * tangleAmt;
      const snagY = Math.cos(idx * 1.1 + seed * 2.3) * 11 * tangleAmt;
      const pull = Math.pow(tangleAmt, 1.35) * 0.34;
      const tx = p.x + (centerX - p.x) * pull + coil + snagX;
      const ty = p.y + (centerY - p.y) * pull * 0.55 + loopY + snagY;
      return {
        x: Math.max(boxX + 18, Math.min(boxX + boxW - 18, tx)),
        y: Math.max(boxY + 28, Math.min(boxY + boxH - 16, ty))
      };
    }

    if (tangleAmt > 0.15) {
      const extraLoops = Math.round(3 + tangleAmt * 5);
      for (let l = 0; l < extraLoops; l++) {
        const loopPts = [];
        const lx = boxX + boxW * (0.2 + 0.6 * hash(l * 7.3 + 3));
        const ly = boxY + boxH * (0.34 + 0.36 * hash(l * 5.1 + 9));
        const rx = (34 + hash(l * 3.7) * 68) * tangleAmt;
        const ry = (16 + hash(l * 2.9) * 32) * tangleAmt;
        const rot = (hash(l * 11.3) - 0.5) * Math.PI;
        const segs = 28;
        for (let k = 0; k <= segs; k++) {
          const a = (k / segs) * Math.PI * 2;
          const u = Math.cos(a) * rx;
          const v = Math.sin(a * (l % 2 === 0 ? 1 : 2)) * ry;
          loopPts.push({
            x: Math.max(boxX + 18, Math.min(boxX + boxW - 18, lx + u * Math.cos(rot) - v * Math.sin(rot))),
            y: Math.max(boxY + 28, Math.min(boxY + boxH - 16, ly + u * Math.sin(rot) + v * Math.cos(rot)))
          });
        }
        ctx.save();
        ctx.lineCap = "round";
        ctx.lineJoin = "round";
        ctx.strokeStyle = "rgba(33, 86, 51, 0.85)";
        ctx.lineWidth = 2.8;
        ctx.beginPath();
        loopPts.forEach((pt, idx) => (idx === 0 ? ctx.moveTo(pt.x, pt.y) : ctx.lineTo(pt.x, pt.y)));
        ctx.stroke();
        ctx.strokeStyle = "rgba(95, 165, 112, 0.28)";
        ctx.lineWidth = 0.9;
        ctx.stroke();
        ctx.restore();
      }
    }

    const bulbs = [];
    strokesWorld.forEach((st) => {
      const warped = st.pts.map((p, idx) => warpPoint(p, st.seed, idx));
      if (st.isJumper && tangleAmt < 0.08) {
        ctx.save();
        ctx.strokeStyle = "rgba(42, 98, 60, 0.34)";
        ctx.lineWidth = 1.4;
        ctx.setLineDash([3, 3]);
        ctx.beginPath();
        warped.forEach((pt, idx) => (idx === 0 ? ctx.moveTo(pt.x, pt.y) : ctx.lineTo(pt.x, pt.y)));
        ctx.stroke();
        ctx.restore();
        return;
      }

      ctx.save();
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
        ctx.strokeStyle = "rgba(0,0,0,0.42)";
      ctx.lineWidth = pal.light ? 3.2 : 4.2;
      ctx.beginPath();
      warped.forEach((pt, idx) => (idx === 0 ? ctx.moveTo(pt.x + 1, pt.y + 1.6) : ctx.lineTo(pt.x + 1, pt.y + 1.6)));
      if (!pal.light) ctx.stroke();

      ctx.strokeStyle = pal.cord;
      ctx.lineWidth = 2.8;
      ctx.stroke();

      ctx.strokeStyle = pal.light ? "rgba(30, 68, 50, 0.18)" : "rgba(140, 178, 148, 0.34)";
      ctx.lineWidth = 0.9;
      ctx.setLineDash([4, 5]);
      ctx.stroke();
      ctx.restore();

      for (let i = 0; i < warped.length; i += 3) {
        const p = warped[i];
        const prev = warped[Math.max(0, i - 1)];
        const next = warped[Math.min(warped.length - 1, i + 1)];
        const ang = Math.atan2(next.y - prev.y, next.x - prev.x);
        const bIdx = bulbs.length;
        const bKey = bandKey + ":" + st.charIdx + ":" + bIdx;
        const charBroken = brokenChars.has(bandKey + ":" + st.charIdx);
        const isLoose = looseBulbs.has(bKey);
        const isShunted = kintsugiShunts.has(bKey);
        bulbs.push({
          x: p.x,
          y: p.y,
          ang: ang + (tangleAmt > 0.01 ? (hash(st.seed * 19 + i) - 0.5) * 1.9 * tangleAmt : 0),
          color: isShunted ? "#e2b574" : colors[(bulbs.length + st.seed) % colors.length],
          phase: hash(st.seed * 31 + i) * Math.PI * 2,
          bKey: bKey,
          charBroken: charBroken,
          isLoose: isLoose,
          isShunted: isShunted
        });
      }
    });

    bulbs.forEach((b) => {
      if (!b.charBroken) {
        drawBulb(ctx, b, 1);
      }
    });
    bulbs.forEach((b) => {
      if (b.charBroken) {
        // Dark unlit glass bulb on broken 1950s series circuit
        ctx.save();
        ctx.translate(b.x, b.y);
        ctx.rotate(b.ang + Math.PI * 0.5);
        ctx.fillStyle = "#5c4d35";
        ctx.fillRect(-2, -1.3, 4, 2.6);
        ctx.fillStyle = pal.light ? "#cfc5b6" : "#262b30";
        ctx.beginPath();
        ctx.ellipse(0, -4.8, 2.7, 3.9, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = "#5f554a";
        ctx.lineWidth = 0.7;
        ctx.stroke();
        ctx.restore();
        if (b.isLoose) {
          ctx.save();
          const pulse = reducedMotion ? 1 : 0.65 + 0.35 * Math.sin(animTime * 4.2);
          ctx.strokeStyle = "rgba(214, 173, 92, " + pulse.toFixed(2) + ")";
          ctx.lineWidth = 1.4;
          ctx.setLineDash([3, 2]);
          ctx.beginPath();
          ctx.arc(b.x, b.y, 9, 0, Math.PI * 2);
          ctx.stroke();
          ctx.restore();
        }
      } else {
        drawBulbGlass(ctx, b, 1);
        if (b.isShunted) {
          // Kintsugi 24k gold brass crimp collar bridging the repaired filament
          ctx.save();
          ctx.strokeStyle = "#d6ad5c";
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.arc(b.x, b.y, 7.5, 0, Math.PI * 2);
          ctx.stroke();
          ctx.restore();
        }
      }
      stageHitBulbs.push({ x: b.x, y: b.y, r: 12, key: b.bKey });
    });
  }

  function drawBandLabel(label, sublabel, x, y, w) {
    const pal = PALETTES[paletteIdx];
    ctx.save();
    ctx.font = "600 12px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = pal.labelFg;
    ctx.fillText(label, x + 14, y + 22);
    ctx.font = "400 12px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = pal.labelMuted;
    const tw = ctx.measureText(sublabel).width;
    if (w > 280) {
      ctx.fillText(sublabel, x + w - tw - 14, y + 22);
    }
    ctx.restore();
  }

  function renderMain() {
    const pal = PALETTES[paletteIdx];
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const cssW = canvas.clientWidth || 960;
    const cssH = canvas.clientHeight || 460;
    if (canvas.width !== Math.round(cssW * dpr) || canvas.height !== Math.round(cssH * dpr)) {
      canvas.width = Math.round(cssW * dpr);
      canvas.height = Math.round(cssH * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    ctx.fillStyle = pal.bg;
    ctx.fillRect(0, 0, cssW, cssH);

    const word = wordInput.value || "MERRY";
    const tangleAmt = (100 - untanglePct) / 100;
    const tangleShown = Math.round(100 - untanglePct);
    stageHitBulbs = [];

    if (mode === "split") {
      const halfH = Math.floor(cssH / 2);
      drawBandLabel("01 · TANGLED", "ATTIC KNOT (" + tangleShown + "%)", 0, 0, cssW);
      drawCordAndBulbs(word, 0, 0, cssW, halfH, tangleAmt, "top");

      ctx.strokeStyle = pal.divider;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(0, halfH + 0.5);
      ctx.lineTo(cssW, halfH + 0.5);
      ctx.stroke();

      drawBandLabel("02 · UNTANGLED", "MONOLINE GLYPHS (100%)", 0, halfH, cssW);
      drawCordAndBulbs(word, 0, halfH, cssW, cssH - halfH, 0, "bot");
    } else if (mode === "tangled") {
      drawBandLabel("01 · MORPH", Math.round(untanglePct) + "% UNTANGLED", 0, 0, cssW);
      drawCordAndBulbs(word, 0, 0, cssW, cssH, tangleAmt, "single");
    } else {
      drawBandLabel("02 · UNTANGLED", pal.label.toUpperCase(), 0, 0, cssW);
      drawCordAndBulbs(word, 0, 0, cssW, cssH, 0, "single");
    }
  }

  function renderAlphabet() {
    const pal = PALETTES[paletteIdx];
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const cssW = alphaCanvas.clientWidth || 960;
    const cssH = alphaCanvas.clientHeight || 290;
    if (alphaCanvas.width !== Math.round(cssW * dpr) || alphaCanvas.height !== Math.round(cssH * dpr)) {
      alphaCanvas.width = Math.round(cssW * dpr);
      alphaCanvas.height = Math.round(cssH * dpr);
    }
    alphaCtx.setTransform(dpr, 0, 0, dpr, 0, 0);

    alphaCtx.fillStyle = pal.bg;
    alphaCtx.fillRect(0, 0, cssW, cssH);

    const cols = cssW < 560 ? 6 : 9;
    const rows = Math.ceil(ALPHABET_CHARS.length / cols);
    const cellW = cssW / cols;
    const cellH = cssH / rows;
    const colors = activeColors();
    alphaHitCells = [];

    // Crisp hairline grid
    alphaCtx.strokeStyle = pal.grid;
    alphaCtx.lineWidth = 1;
    for (let c = 1; c < cols; c++) {
      const gx = Math.round(c * cellW) + 0.5;
      alphaCtx.beginPath();
      alphaCtx.moveTo(gx, 0);
      alphaCtx.lineTo(gx, cssH);
      alphaCtx.stroke();
    }
    for (let r = 1; r < rows; r++) {
      const gy = Math.round(r * cellH) + 0.5;
      alphaCtx.beginPath();
      alphaCtx.moveTo(0, gy);
      alphaCtx.lineTo(cssW, gy);
      alphaCtx.stroke();
    }

    ALPHABET_CHARS.forEach((ch, idx) => {
      const col = idx % cols;
      const row = Math.floor(idx / cols);
      const x = col * cellW;
      const y = row * cellH;
      alphaHitCells.push({ ch: ch, x: x, y: y, w: cellW, h: cellH });

      const gh = Math.min(cellH * 0.54, 42);
      const gw = Math.min(gh * 0.68, cellW * 0.48);
      const ox = x + (cellW - gw) * 0.5;
      const oy = y + (cellH - gh) * 0.5 - 4;
      const glyph = GLYPHS[ch];
      const bulbs = [];

      glyph.forEach((rawStroke, si) => {
        const pts = rawStroke.map(([px, py]) => ({ x: ox + px * gw, y: oy + py * gh }));
        const dense = resamplePolyline(pts, 5.2);

        alphaCtx.save();
        alphaCtx.lineCap = "round";
        alphaCtx.lineJoin = "round";
        alphaCtx.strokeStyle = pal.cord;
        alphaCtx.lineWidth = 1.9;
        alphaCtx.beginPath();
        dense.forEach((pt, pi) => (pi === 0 ? alphaCtx.moveTo(pt.x, pt.y) : alphaCtx.lineTo(pt.x, pt.y)));
        alphaCtx.stroke();
        alphaCtx.restore();

        for (let i = 0; i < dense.length; i += 2) {
          const p = dense[i];
          const prev = dense[Math.max(0, i - 1)];
          const next = dense[Math.min(dense.length - 1, i + 1)];
          bulbs.push({
            x: p.x,
            y: p.y,
            ang: Math.atan2(next.y - prev.y, next.x - prev.x),
            color: colors[(idx + si + bulbs.length) % colors.length],
            phase: hash(idx * 7 + i) * Math.PI * 2
          });
        }
      });

      bulbs.forEach((b) => drawBulb(alphaCtx, b, 0.5));
      bulbs.forEach((b) => drawBulbGlass(alphaCtx, b, 0.52));

      alphaCtx.font = "500 11px ui-monospace, SFMono-Regular, Menlo, monospace";
      alphaCtx.fillStyle = pal.labelMuted;
      alphaCtx.fillText(ch, x + 7, y + cellH - 6);
    });
  }

  function renderAll() {
    renderMain();
    renderAlphabet();
  }

  function tick(ts) {
    animTime = ts * 0.001;

    if (springAnim) {
      const elapsed = (ts - springAnim.startTs) / springAnim.duration;
      if (elapsed >= 1) {
        untanglePct = springAnim.to;
        springAnim = null;
        syncControls();
      } else {
        // Gentle ease-out cubic with slight elastic settle
        const t = elapsed;
        const ease = 1 - Math.pow(1 - t, 3);
        untanglePct = springAnim.from + (springAnim.to - springAnim.from) * ease;
        syncControls();
      }
    }

    renderAll();
    if (!reducedMotion || springAnim) {
      requestAnimationFrame(tick);
    }
  }

  function startPullAnimation(targetPct) {
    if (reducedMotion) {
      untanglePct = targetPct;
      syncControls();
      renderAll();
      return;
    }
    springAnim = {
      from: untanglePct,
      to: targetPct,
      startTs: performance.now(),
      duration: 850
    };
    requestAnimationFrame(tick);
  }

  function flashButton(btn, label, revertLabel) {
    btn.textContent = label;
    btn.classList.add("is-confirmed");
    window.setTimeout(() => {
      btn.textContent = revertLabel;
      btn.classList.remove("is-confirmed");
    }, 1800);
  }

  modeBtns.split.addEventListener("click", () => { mode = "split"; syncControls(); renderMain(); });
  modeBtns.tangled.addEventListener("click", () => { mode = "tangled"; syncControls(); renderMain(); });
  modeBtns.untangled.addEventListener("click", () => { mode = "untangled"; syncControls(); renderMain(); });

  slider.addEventListener("input", () => {
    springAnim = null;
    untanglePct = Number(slider.value);
    if (mode === "untangled") mode = "tangled";
    syncControls();
    renderMain();
  });

  pullBtn.addEventListener("click", () => {
    const nextTarget = untanglePct >= 98 ? 12 : 100;
    playVintageClick(nextTarget === 100);
    if (mode === "untangled") mode = "tangled";
    startPullAnimation(nextTarget);
  });

  if (soundBtn) {
    soundBtn.addEventListener("click", () => {
      soundOn = !soundOn;
      soundBtn.textContent = soundOn ? "Sound: ON" : "Sound: OFF";
      if (soundOn) playVintageClick(true);
    });
  }

  if (cardUntangleBtn) {
    cardUntangleBtn.addEventListener("click", () => {
      const nextTarget = untanglePct >= 98 ? 6 : 100;
      playVintageClick(nextTarget === 100);
      mode = "tangled";
      startPullAnimation(nextTarget);
    });
  }

  if (crimpShuntBtn) {
    crimpShuntBtn.addEventListener("click", () => {
      looseBulbs.forEach((key) => kintsugiShunts.add(key));
      looseBulbs.clear();
      rebuildBrokenChars();
      playVintageClick(true);
      renderMain();
    });
  }

  if (fixBulbsBtn) {
    fixBulbsBtn.addEventListener("click", () => {
      looseBulbs.clear();
      kintsugiShunts.clear();
      rebuildBrokenChars();
      playVintageClick(true);
      renderMain();
    });
  }

  canvas.addEventListener("click", (evt) => {
    const rect = canvas.getBoundingClientRect();
    const mx = evt.clientX - rect.left;
    const my = evt.clientY - rect.top;
    let best = null;
    let bestD = Infinity;
    for (let i = 0; i < stageHitBulbs.length; i++) {
      const hb = stageHitBulbs[i];
      const d = Math.hypot(mx - hb.x, my - hb.y);
      if (d <= hb.r && d < bestD) {
        best = hb;
        bestD = d;
      }
    }
    if (!best) return;
    if (kintsugiShunts.has(best.key)) {
      kintsugiShunts.delete(best.key);
      looseBulbs.add(best.key);
      rebuildBrokenChars();
      playVintageClick(false);
      renderMain();
      return;
    }
    const nowLoose = !looseBulbs.has(best.key);
    if (nowLoose) {
      looseBulbs.add(best.key);
    } else {
      looseBulbs.delete(best.key);
    }
    rebuildBrokenChars();
    playVintageClick(!nowLoose);
    renderMain();
  });

  paletteBtn.addEventListener("click", () => {
    paletteIdx = (paletteIdx + 1) % PALETTES.length;
    syncUrl();
    syncControls();
    renderAll();
  });

  wordInput.addEventListener("input", () => {
    syncUrl();
    renderMain();
  });

  if (copyCardBtn) {
    copyCardBtn.addEventListener("click", () => {
      const cardUrl = new URL(window.location.href);
      const cleanWord = (wordInput.value || "MERRY").trim().toUpperCase();
      cardUrl.searchParams.set("card", "1");
      cardUrl.searchParams.set("word", cleanWord);
      if (paletteIdx > 0) {
        cardUrl.searchParams.set("palette", PALETTES[paletteIdx].id);
      } else {
        cardUrl.searchParams.delete("palette");
      }
      const out = cardUrl.toString();
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(out).then(() => {
          flashButton(copyCardBtn, "Card Copied", "Card Link");
        }).catch(() => {
          flashButton(copyCardBtn, "Copy Failed", "Card Link");
        });
      } else {
        window.prompt("Copy your unwrap card link:", out);
      }
    });
  }

  if (printCardBtn) {
    printCardBtn.addEventListener("click", () => {
      const prevIdx = paletteIdx;
      const barytaIdx = PALETTES.findIndex((p) => p.id === "baryta");
      if (barytaIdx >= 0) {
        paletteIdx = barytaIdx;
        renderMain();
      }
      window.print();
      window.setTimeout(() => {
        paletteIdx = prevIdx;
        renderAll();
      }, 250);
    });
  }

  copyBtn.addEventListener("click", () => {
    syncUrl();
    const shareUrl = window.location.href;
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(shareUrl).then(() => {
        flashButton(copyBtn, "Copied", "Copy Link");
      }).catch(() => {
        flashButton(copyBtn, "Copy Failed", "Copy Link");
      });
    } else {
      window.prompt("Copy your holiday card link:", shareUrl);
    }
  });

  saveBtn.addEventListener("click", () => {
    renderMain();
    const a = document.createElement("a");
    const cleanName = (wordInput.value || "merry").toLowerCase().replace(/[^a-z0-9]/g, "") || "merry";
    a.download = "christmas-lights-" + cleanName + "-" + PALETTES[paletteIdx].id + ".png";
    a.href = canvas.toDataURL("image/png");
    a.click();
  });

  alphaCanvas.addEventListener("click", (evt) => {
    const rect = alphaCanvas.getBoundingClientRect();
    const mx = evt.clientX - rect.left;
    const my = evt.clientY - rect.top;
    const hit = alphaHitCells.find((c) => mx >= c.x && mx <= c.x + c.w && my >= c.y && my <= c.y + c.h);
    if (!hit) return;
    if ((wordInput.value || "").length < 14) {
      wordInput.value = (wordInput.value || "") + hit.ch;
    } else {
      wordInput.value = hit.ch;
    }
    syncUrl();
    renderMain();
  });

  window.addEventListener("resize", renderAll);

  syncControls();
  renderAll();
  if (!reducedMotion) {
    requestAnimationFrame(tick);
  }
})();
