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

  // Single-cord continuous cursive wire alphabet (a-z + &):
  // main stroke runs continuously [0, entryY] -> [1, exitY] (0.46 for high-bridge b/o/v/w, 0.74 baseline exit).
  const CURSIVE_GLYPHS = {
    a: { hi: false, main: [[0.0, 0.74], [0.15, 0.48], [0.42, 0.35], [0.64, 0.46], [0.54, 0.80], [0.24, 0.82], [0.20, 0.56], [0.48, 0.36], [0.70, 0.44], [0.74, 0.82], [1.0, 0.74]] },
    b: { hi: true, main: [[0.0, 0.74], [0.26, 0.38], [0.42, -0.12], [0.22, -0.10], [0.18, 0.46], [0.26, 0.84], [0.62, 0.82], [0.74, 0.56], [0.52, 0.44], [0.76, 0.48], [1.0, 0.46]] },
    c: { hi: false, main: [[0.0, 0.74], [0.20, 0.46], [0.52, 0.35], [0.72, 0.44], [0.52, 0.36], [0.22, 0.54], [0.30, 0.82], [0.66, 0.84], [1.0, 0.74]] },
    d: { hi: false, main: [[0.0, 0.74], [0.16, 0.50], [0.42, 0.36], [0.62, 0.52], [0.48, 0.82], [0.22, 0.78], [0.22, 0.50], [0.52, 0.36], [0.70, 0.16], [0.74, -0.12], [0.72, 0.48], [0.78, 0.83], [1.0, 0.74]] },
    e: { hi: false, main: [[0.0, 0.74], [0.34, 0.62], [0.66, 0.46], [0.50, 0.34], [0.22, 0.48], [0.26, 0.80], [0.62, 0.84], [1.0, 0.74]] },
    f: { hi: false, main: [[0.0, 0.74], [0.32, 0.36], [0.52, -0.12], [0.32, -0.10], [0.30, 0.50], [0.32, 1.22], [0.54, 1.20], [0.52, 0.82], [0.34, 0.68], [0.68, 0.68], [1.0, 0.74]] },
    g: { hi: false, main: [[0.0, 0.74], [0.16, 0.50], [0.44, 0.35], [0.68, 0.48], [0.50, 0.80], [0.22, 0.76], [0.24, 0.48], [0.66, 0.42], [0.70, 0.86], [0.62, 1.24], [0.34, 1.24], [0.34, 0.96], [0.70, 0.80], [1.0, 0.74]] },
    h: { hi: false, main: [[0.0, 0.74], [0.26, 0.36], [0.42, -0.12], [0.22, -0.10], [0.20, 0.46], [0.22, 0.84], [0.30, 0.50], [0.56, 0.38], [0.72, 0.54], [0.76, 0.83], [1.0, 0.74]] },
    i: { hi: false, main: [[0.0, 0.74], [0.34, 0.56], [0.48, 0.36], [0.50, 0.82], [0.74, 0.84], [1.0, 0.74]], dot: [0.50, 0.16] },
    j: { hi: false, main: [[0.0, 0.74], [0.34, 0.56], [0.54, 0.36], [0.56, 0.88], [0.48, 1.24], [0.24, 1.22], [0.26, 0.96], [0.64, 0.80], [1.0, 0.74]], dot: [0.55, 0.16] },
    k: { hi: false, main: [[0.0, 0.74], [0.24, 0.36], [0.40, -0.12], [0.20, -0.10], [0.18, 0.46], [0.20, 0.84], [0.28, 0.58], [0.64, 0.38], [0.58, 0.54], [0.32, 0.60], [0.68, 0.83], [1.0, 0.74]] },
    l: { hi: false, main: [[0.0, 0.74], [0.34, 0.38], [0.54, -0.12], [0.32, -0.10], [0.28, 0.48], [0.42, 0.83], [0.72, 0.84], [1.0, 0.74]] },
    m: { hi: false, main: [[0.0, 0.74], [0.12, 0.40], [0.16, 0.84], [0.22, 0.44], [0.38, 0.38], [0.46, 0.84], [0.52, 0.44], [0.68, 0.38], [0.78, 0.82], [1.0, 0.74]] },
    n: { hi: false, main: [[0.0, 0.74], [0.18, 0.40], [0.22, 0.84], [0.32, 0.46], [0.56, 0.38], [0.72, 0.54], [0.76, 0.83], [1.0, 0.74]] },
    o: { hi: true, main: [[0.0, 0.74], [0.18, 0.66], [0.46, 0.84], [0.74, 0.62], [0.54, 0.35], [0.22, 0.46], [0.36, 0.54], [0.72, 0.48], [1.0, 0.46]] },
    p: { hi: false, main: [[0.0, 0.74], [0.20, 0.48], [0.24, 1.24], [0.24, 0.50], [0.52, 0.36], [0.74, 0.56], [0.52, 0.82], [0.28, 0.76], [0.68, 0.82], [1.0, 0.74]] },
    q: { hi: false, main: [[0.0, 0.74], [0.16, 0.50], [0.44, 0.35], [0.66, 0.50], [0.46, 0.80], [0.22, 0.74], [0.26, 0.46], [0.66, 0.42], [0.68, 1.24], [0.84, 1.12], [0.74, 0.82], [1.0, 0.74]] },
    r: { hi: false, main: [[0.0, 0.74], [0.22, 0.50], [0.29, 0.32], [0.25, 0.42], [0.60, 0.38], [0.66, 0.82], [1.0, 0.74]] },
    s: { hi: false, main: [[0.0, 0.74], [0.30, 0.50], [0.44, 0.32], [0.68, 0.58], [0.54, 0.84], [0.26, 0.78], [0.66, 0.82], [1.0, 0.74]] },
    t: { hi: false, main: [[0.0, 0.74], [0.34, 0.42], [0.46, -0.04], [0.44, 0.48], [0.52, 0.83], [0.76, 0.84], [1.0, 0.74]], bar: [[0.24, 0.25], [0.68, 0.23]] },
    u: { hi: false, main: [[0.0, 0.74], [0.20, 0.38], [0.24, 0.78], [0.46, 0.84], [0.68, 0.58], [0.70, 0.38], [0.74, 0.82], [1.0, 0.74]] },
    v: { hi: true, main: [[0.0, 0.74], [0.20, 0.38], [0.46, 0.84], [0.72, 0.42], [0.84, 0.48], [1.0, 0.46]] },
    w: { hi: true, main: [[0.0, 0.74], [0.14, 0.38], [0.28, 0.84], [0.46, 0.46], [0.64, 0.84], [0.80, 0.42], [0.90, 0.48], [1.0, 0.46]] },
    x: { hi: false, main: [[0.0, 0.74], [0.22, 0.38], [0.68, 0.84], [1.0, 0.74]], bar: [[0.66, 0.38], [0.22, 0.84]] },
    y: { hi: false, main: [[0.0, 0.74], [0.18, 0.38], [0.24, 0.78], [0.48, 0.82], [0.68, 0.40], [0.68, 0.90], [0.58, 1.24], [0.32, 1.22], [0.34, 0.96], [0.70, 0.80], [1.0, 0.74]] },
    z: { hi: false, main: [[0.0, 0.74], [0.26, 0.40], [0.66, 0.40], [0.32, 0.76], [0.64, 0.86], [0.58, 1.24], [0.30, 1.22], [0.34, 0.96], [0.70, 0.80], [1.0, 0.74]] },
    "&": { hi: false, main: [[0.0, 0.74], [0.74, 0.84], [0.24, 0.32], [0.42, 0.08], [0.64, 0.20], [0.52, 0.44], [0.18, 0.70], [0.38, 0.86], [0.76, 0.62], [1.0, 0.74]] }
  };

  const PALETTES = [
    { id: "terracotta", label: "Terracotta Hearth", bg: "#151412", cord: "#244c36", labelFg: "#e7ded1", labelMuted: "#a89c8e", divider: "#3e322c", grid: "#29231f", light: false, colors: ["#d9825b", "#c96844", "#e2b574", "#72a37d", "#efe3ce"] },
    { id: "gingerbread", label: "Gingerbread & Icing", bg: "#211712", cord: "#dfd3c1", labelFg: "#efe4d2", labelMuted: "#b69f89", divider: "#4a3528", grid: "#31231b", light: false, colors: ["#cf724e", "#d6ad5c", "#6fa07a", "#efe4d2", "#c85a48"] },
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
  const printCanvas = document.getElementById("printLightsCanvas");
  const printCtx = printCanvas ? printCanvas.getContext("2d") : null;
  const printFromValue = document.getElementById("printFromValue");
  const printFrontKicker = document.getElementById("printFrontKicker");
  const printFrontMotto = document.getElementById("printFrontMotto");

  const modeBtns = {
    split: document.getElementById("modeSplit"),
    tangled: document.getElementById("modeTangled"),
    untangled: document.getElementById("modeUntangled")
  };
  const slider = document.getElementById("untangleSlider");
  const readout = document.getElementById("untangleReadout");
  const pullBtn = document.getElementById("pullTautBtn");
  const styleBtn = document.getElementById("styleBtn");
  const paletteBtn = document.getElementById("paletteBtn");
  const hearthBtn = document.getElementById("hearthBtn");
  const playStrandBtn = document.getElementById("playStrandBtn");
  const wordInput = document.getElementById("wordInput");
  const fromInput = document.getElementById("fromInput");
  const inspireBtn = document.getElementById("inspireBtn");
  const copyCardBtn = document.getElementById("copyCardBtn");
  const copyBtn = document.getElementById("copyLinkBtn");
  const printCardBtn = document.getElementById("printCardBtn");
  const saveBtn = document.getElementById("savePngBtn");
  const soundBtn = document.getElementById("soundBtn");
  const crimpShuntBtn = document.getElementById("crimpShuntBtn");
  const fixBulbsBtn = document.getElementById("fixBulbsBtn");
  const stageWrap = document.getElementById("stageWrap");
  const giftBoxStage = document.getElementById("giftBoxStage");
  const giftTag = document.getElementById("giftTag");
  const giftBoxTitle = document.getElementById("giftBoxTitle");
  const openGiftBoxBtn = document.getElementById("openGiftBoxBtn");
  const cardRevealBar = document.getElementById("cardRevealBar");
  const cardFromNote = document.getElementById("cardFromNote");
  const cardUntangleBtn = document.getElementById("cardUntangleBtn");
  const giftActBar = document.getElementById("giftActBar");
  const giftActKicker = document.getElementById("giftActKicker");
  const giftStepNote = document.getElementById("giftStepNote");
  const giftPrimaryBtn = document.getElementById("giftPrimaryBtn");
  const giftHearthBtn = document.getElementById("giftHearthBtn");
  const giftPlayBtn = document.getElementById("giftPlayBtn");
  const giftPrintBtn = document.getElementById("giftPrintBtn");
  const statusNote = document.getElementById("statusNote");
  const fontTestInput = document.getElementById("fontTestInput");
  const otfTesterNote = document.getElementById("otfTesterNote");
  const fmColor = document.getElementById("fmColor");
  const fmCursive = document.getElementById("fmCursive");
  const fmTerracotta = document.getElementById("fmTerracotta");
  const fmLumen = document.getElementById("fmLumen");
  const fmVf = document.getElementById("fmVf");
  const fmUntangled = document.getElementById("fmUntangled");
  const fmTangled = document.getElementById("fmTangled");
  const cursiveFeatureRow = document.getElementById("cursiveFeatureRow");
  const cursivePalBtns = Array.prototype.slice.call(document.querySelectorAll("[data-cursive-pal]"));
  const cursivePlugBtn = document.getElementById("cursivePlugBtn");
  const cursiveSs01Btn = document.getElementById("cursiveSs01Btn");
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
  } else if (wordInput.value === "GINGERBREAD") {
    const gbIdx = PALETTES.findIndex((p) => p.id === "gingerbread");
    if (gbIdx >= 0) paletteIdx = gbIdx;
  }

  const isGiftMode = params.get("gift") === "1";
  const isCardMode = !isGiftMode && params.get("card") === "1";
  let isCursive = (params.get("style") || "").toLowerCase() === "cursive";
  let lastTopCrossings = 0;
  let lastBotCrossings = 0;
  let lastSingleCrossings = 0;
  let fromParam = (params.get("from") || "").toUpperCase().replace(/[^A-Z0-9 .&-]/g, "").slice(0, 20);
  if (fromInput && fromParam) {
    fromInput.value = fromParam;
  }
  let mode = (isGiftMode || isCardMode) ? "tangled" : "split";
  let untanglePct = (isGiftMode || isCardMode) ? 6 : 12;
  let giftAct = isGiftMode ? 1 : 0; // 0=off, 1=sealed box, 2=untangle, 2.5=loose bulb, 3=lit keepsake
  let hearthMode = params.get("hearth") === "1";
  let pluggedIn = true;
  let powerLevel = 1;
  let plugHitBox = null;
  let dragActive = false;
  let dragStartX = 0;
  let dragStartPct = 0;
  let didDrag = false;
  let lastRatchet = 0;
  let suppressClickUntil = 0;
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
  let playTimer = null;
  let playCharIdx = -1;
  let prevWordLen = (wordInput.value || "").length;

  const PENTATONIC = [293.66, 329.63, 369.99, 440.0, 493.88, 587.33, 659.25, 739.99, 880.0, 987.77, 1174.66];
  const INSPIRE_WORDS = ["MERRY", "NOEL", "GINGERBREAD", "HOLLY & IVY", "MISTLETOE", "CANDY CANE", "JINGLE BELLS", "SILENT NIGHT"];
  let inspireIdx = Math.max(0, INSPIRE_WORDS.indexOf(wordInput.value));

  const BOKEH_ORBS = Array.from({ length: 18 }, (_, i) => ({
    xFrac: (Math.sin(i * 19.3 + 4.1) * 0.5 + 0.5),
    yFrac: (Math.cos(i * 11.7 + 2.3) * 0.5 + 0.5),
    r: 18 + (i % 5) * 14,
    speed: 0.015 + (i % 4) * 0.006,
    phase: i * 1.15,
    warmIdx: i % 3
  }));

  function currentHearthBreath() {
    if (!hearthMode) return 1;
    if (reducedMotion) return 0.85;
    return 0.48 + 0.52 * (0.5 - 0.5 * Math.cos((animTime * Math.PI * 2) / 10.0));
  }

  function syncHearthButtons() {
    document.body.classList.toggle("is-hearth-on", hearthMode);
    if (hearthBtn) {
      hearthBtn.classList.toggle("active", hearthMode);
      hearthBtn.textContent = hearthMode ? "Hearth 0.1Hz: ON" : "Hearth 0.1Hz";
    }
    if (giftHearthBtn) {
      giftHearthBtn.classList.toggle("active", hearthMode);
      giftHearthBtn.textContent = hearthMode ? "Hearth 0.1Hz: ON" : "Hearth 0.1Hz";
    }
  }

  function ensureAudio() {
    if (!soundOn) return null;
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return null;
      if (!audioCtx) audioCtx = new AC();
      if (audioCtx.state === "suspended") audioCtx.resume();
      return audioCtx;
    } catch (e) {
      return null;
    }
  }

  function playBakeliteThunk(pluggingIn) {
    const ac = ensureAudio();
    if (!ac) return;
    const now = ac.currentTime;
    const osc = ac.createOscillator();
    const gain = ac.createGain();
    osc.type = "triangle";
    osc.frequency.setValueAtTime(pluggingIn ? 260 : 190, now);
    osc.frequency.exponentialRampToValueAtTime(pluggingIn ? 140 : 95, now + 0.07);
    gain.gain.setValueAtTime(0.06, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.075);
    osc.connect(gain);
    gain.connect(ac.destination);
    osc.start(now);
    osc.stop(now + 0.08);
  }

  function playBoxOpen() {
    const ac = ensureAudio();
    if (!ac) return;
    const now = ac.currentTime;
    const osc = ac.createOscillator();
    const gain = ac.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(320, now);
    osc.frequency.exponentialRampToValueAtTime(180, now + 0.09);
    gain.gain.setValueAtTime(0.04, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.095);
    osc.connect(gain);
    gain.connect(ac.destination);
    osc.start(now);
    osc.stop(now + 0.1);
  }

  function playBrassChime() {
    const ac = ensureAudio();
    if (!ac) return;
    const now = ac.currentTime;
    const osc = ac.createOscillator();
    const gain = ac.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(2080, now);
    osc.frequency.exponentialRampToValueAtTime(1460, now + 0.095);
    gain.gain.setValueAtTime(0.045, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.11);
    osc.connect(gain);
    gain.connect(ac.destination);
    osc.start(now);
    osc.stop(now + 0.12);
  }

  function playRevealChord() {
    const ac = ensureAudio();
    if (!ac) return;
    const notes = [587.33, 739.99, 880.0, 1174.66];
    const now = ac.currentTime;
    notes.forEach((freq, i) => {
      const start = now + i * 0.075;
      const osc = ac.createOscillator();
      const gain = ac.createGain();
      osc.type = i % 2 === 0 ? "sine" : "triangle";
      osc.frequency.setValueAtTime(freq, start);
      gain.gain.setValueAtTime(0.0001, start);
      gain.gain.linearRampToValueAtTime(0.032, start + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.0008, start + 0.44);
      osc.connect(gain);
      gain.connect(ac.destination);
      osc.start(start);
      osc.stop(start + 0.46);
    });
  }

  function playLetterChime(ch) {
    const ac = ensureAudio();
    if (!ac || !ch || ch === " ") return;
    const freq = PENTATONIC[ch.toUpperCase().charCodeAt(0) % PENTATONIC.length];
    const now = ac.currentTime;
    const osc = ac.createOscillator();
    const harm = ac.createOscillator();
    const gain = ac.createGain();
    osc.type = "sine";
    harm.type = "triangle";
    osc.frequency.setValueAtTime(freq, now);
    harm.frequency.setValueAtTime(freq * 2, now);
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.linearRampToValueAtTime(0.036, now + 0.015);
    gain.gain.exponentialRampToValueAtTime(0.0007, now + 0.36);
    osc.connect(gain);
    harm.connect(gain);
    gain.connect(ac.destination);
    osc.start(now);
    harm.start(now);
    osc.stop(now + 0.38);
    harm.stop(now + 0.38);
  }

  function syncPlayButtons(playing) {
    if (playStrandBtn) {
      playStrandBtn.classList.toggle("active", playing);
      playStrandBtn.textContent = playing ? "Stop Strand" : "Play Strand";
    }
    if (giftPlayBtn) {
      giftPlayBtn.classList.toggle("active", playing);
      giftPlayBtn.textContent = playing ? "Stop Strand" : "Play Strand";
    }
  }

  function stopStrandPlayback() {
    if (playTimer !== null) {
      window.clearTimeout(playTimer);
      playTimer = null;
    }
    playCharIdx = -1;
    syncPlayButtons(false);
    renderMain();
  }

  function startStrandPlayback() {
    if (playTimer !== null) {
      stopStrandPlayback();
      return;
    }
    if (!pluggedIn) {
      pluggedIn = true;
      powerLevel = 1;
    }
    const clean = (wordInput.value || "MERRY").toUpperCase().replace(/[^A-Z0-9!?& ]/g, "").trim() || "MERRY";
    const chars = clean.split("");
    const activeIndices = [];
    chars.forEach((ch, i) => {
      if (ch !== " ") activeIndices.push(i);
    });
    if (!activeIndices.length) return;
    syncPlayButtons(true);
    let step = 0;
    function runStep() {
      if (step >= activeIndices.length) {
        playCharIdx = -1;
        renderMain();
        playRevealChord();
        playTimer = window.setTimeout(stopStrandPlayback, 320);
        return;
      }
      const ci = activeIndices[step++];
      playCharIdx = ci;
      playLetterChime(chars[ci]);
      renderMain();
      playTimer = window.setTimeout(runStep, 240);
    }
    runStep();
  }

  function syncGiftUi() {
    if (!isGiftMode) return;
    const word = (wordInput.value || "MERRY").trim().toUpperCase();
    document.body.classList.add("is-gift-mode");
    if (giftAct === 1) {
      if (giftBoxStage) giftBoxStage.classList.remove("hidden");
      if (stageWrap) stageWrap.classList.add("hidden");
      if (giftActBar) giftActBar.classList.add("hidden");
      if (giftTag) giftTag.textContent = "FOR " + word + (fromParam ? " · FROM " + fromParam : "");
      if (giftBoxTitle) giftBoxTitle.textContent = "A Keepsake String of Lights";
      return;
    }
    if (giftBoxStage) giftBoxStage.classList.add("hidden");
    if (stageWrap) stageWrap.classList.remove("hidden");
    if (giftActBar) giftActBar.classList.remove("hidden");
    if (!giftPrimaryBtn || !giftActKicker || !giftStepNote) return;
    giftPrimaryBtn.classList.remove("btn-kintsugi");
    if (giftAct === 2) {
      giftActKicker.textContent = "ACT II · UNTANGLE THE KNOT";
      giftStepNote.textContent = "Drag right across the cord or tap Pull Taut.";
      giftPrimaryBtn.textContent = "Pull Taut";
      if (giftHearthBtn) giftHearthBtn.classList.add("hidden");
      if (giftPlayBtn) giftPlayBtn.classList.add("hidden");
      if (giftPrintBtn) giftPrintBtn.classList.add("hidden");
    } else if (giftAct === 2.5) {
      giftActKicker.textContent = "ACT II · ONE LOOSE 1950S BULB";
      giftStepNote.textContent = "A blown bulb dimmed the middle letter. Snap a 24k gold collar on it.";
      giftPrimaryBtn.textContent = "Crimp 24k Gold Shunt";
      giftPrimaryBtn.classList.add("btn-kintsugi");
      if (giftHearthBtn) giftHearthBtn.classList.add("hidden");
      if (giftPlayBtn) giftPlayBtn.classList.add("hidden");
      if (giftPrintBtn) giftPrintBtn.classList.add("hidden");
    } else if (giftAct === 3) {
      giftActKicker.textContent = fromParam
        ? "ACT III · LIT FOR " + word + " · FROM " + fromParam
        : "ACT III · FULL ILLUMINATION";
      giftStepNote.textContent = "Warm terracotta & 24k gold shunt lit. Try Play Strand, the Bakelite plug, or Print Card.";
      giftPrimaryBtn.textContent = "Re-Wrap Box";
      if (giftHearthBtn) giftHearthBtn.classList.remove("hidden");
      if (giftPlayBtn) giftPlayBtn.classList.remove("hidden");
      if (giftPrintBtn) giftPrintBtn.classList.remove("hidden");
    }
  }

  function advanceGiftActAfterUntangle() {
    if (!isGiftMode || giftAct !== 2 || untanglePct < 98) return;
    if (looseBulbs.size > 0) {
      giftAct = 2.5;
    } else {
      giftAct = 3;
      hearthMode = true;
      syncHearthButtons();
    }
    syncGiftUi();
  }

  function completeGiftShunt() {
    looseBulbs.forEach((key) => kintsugiShunts.add(key));
    looseBulbs.clear();
    rebuildBrokenChars();
    playBrassChime();
    if (isGiftMode && giftAct === 2.5) {
      giftAct = 3;
      hearthMode = true;
      syncHearthButtons();
      syncGiftUi();
      playRevealChord();
    }
    renderMain();
  }

  function pickMiddleBulbKey() {
    if (!stageHitBulbs.length) return null;
    const letterBulbs = stageHitBulbs.filter((b) => !b.isJumper);
    const pool = letterBulbs.length ? letterBulbs : stageHitBulbs;
    const midIdx = Math.floor(pool.length * 0.5);
    return pool[midIdx].key;
  }

  if (isGiftMode) {
    syncGiftUi();
  } else if (isCardMode) {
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
    cursive: fmCursive,
    terracotta: fmTerracotta,
    lumen: fmLumen,
    vf: fmVf,
    untangled: fmUntangled,
    tangled: fmTangled
  };
  let activeCursivePal = wordInput.value === "GINGERBREAD" ? "gingerbread" : "hearth";
  let cursiveSs01 = false;
  let cursivePlugFrame = true;

  function syncCursiveTesterText() {
    if (!fontTestInput) return;
    let raw = (fontTestInput.value || "").replace(/^\[|\]$/g, "").trim() || "Merry Christmas";
    if (raw === raw.toUpperCase() && !cursiveSs01) {
      raw = raw.toLowerCase();
    }
    fontTestInput.value = cursivePlugFrame ? ("[" + raw + "]") : raw;
  }

  function setFontPreviewMode(nextMode) {
    if (!fontTestInput) return;
    fontTestInput.classList.remove(
      "is-color", "is-cursive", "is-cursive-gingerbread", "is-cursive-print", "is-cursive-multi",
      "is-terracotta-print", "is-lumen", "is-baryta-paper", "is-vf", "is-untangled", "is-tangled"
    );
    if (nextMode === "terracotta") {
      fontTestInput.classList.add("is-terracotta-print");
    } else if (nextMode === "cursive") {
      fontTestInput.classList.add("is-cursive");
      if (activeCursivePal !== "hearth") {
        fontTestInput.classList.add("is-cursive-" + activeCursivePal);
      }
      cursivePalBtns.forEach((b) => {
        b.classList.toggle("active", (b.getAttribute("data-cursive-pal") || "hearth") === activeCursivePal);
      });
      if (cursivePlugBtn) cursivePlugBtn.classList.toggle("active", cursivePlugFrame);
      if (cursiveSs01Btn) cursiveSs01Btn.classList.toggle("active", cursiveSs01);
    } else if (nextMode === "lumen") {
      fontTestInput.classList.add("is-lumen");
      if (lumenBaryta) fontTestInput.classList.add("is-baryta-paper");
    } else {
      fontTestInput.classList.add("is-" + nextMode);
    }
    Object.keys(fontModeBtns).forEach((k) => {
      if (fontModeBtns[k]) fontModeBtns[k].classList.toggle("active", k === nextMode);
    });
    if (cursiveFeatureRow) cursiveFeatureRow.classList.toggle("hidden", nextMode !== "cursive");
    if (vfAxisRow) vfAxisRow.classList.toggle("hidden", nextMode !== "vf");
    if (lumenFeatureRow) lumenFeatureRow.classList.toggle("hidden", nextMode !== "lumen");
    if (nextMode === "vf" && vfTnglSlider) {
      const val = Number(vfTnglSlider.value);
      fontTestInput.style.fontVariationSettings = "'TNGL' " + val;
      fontTestInput.style.fontFeatureSettings = "";
    } else if (nextMode === "cursive") {
      fontTestInput.style.fontVariationSettings = "";
      fontTestInput.style.fontFeatureSettings = cursiveSs01 ? '"ss01" 1, "calt" 1' : '"calt" 1';
    } else if (nextMode === "lumen") {
      fontTestInput.style.fontVariationSettings = "";
      fontTestInput.style.fontFeatureSettings = activeLumenSs ? '"' + activeLumenSs + '" 1' : "";
    } else {
      fontTestInput.style.fontVariationSettings = "";
      fontTestInput.style.fontFeatureSettings = "";
    }
    if (otfTesterNote) {
      if (nextMode === "cursive") {
        otfTesterNote.textContent = "ChristmasLights-Cursive COLRv1: OpenType calt high-bridge joins after b/o/v/w, 4 CPAL palettes, and [word] Bakelite plug + brass finial.";
      } else if (nextMode === "terracotta") {
        otfTesterNote.textContent = "CPAL Palette #1 (Terracotta & Baryta Letterpress): 0% screen-glow halo for clean home cardstock printing.";
      } else if (nextMode === "lumen") {
        otfTesterNote.textContent = "PocketGull Lumen COLR v0: type [NOEL] or [2026] to reveal the 2-prong plug, end finial bulb & ss01-ss06 wiring styles.";
      } else {
        otfTesterNote.textContent = "Live WebFont preview: Single-Cord Cursive COLRv1, Block COLRv1, PocketGull Lumen COLR (ss01-ss06), and Variable TNGL.";
      }
    }
  }

  if (fmColor) fmColor.addEventListener("click", () => setFontPreviewMode("color"));
  if (fmCursive) {
    fmCursive.addEventListener("click", () => {
      syncCursiveTesterText();
      setFontPreviewMode("cursive");
    });
  }
  cursivePalBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeCursivePal = btn.getAttribute("data-cursive-pal") || "hearth";
      setFontPreviewMode("cursive");
    });
  });
  if (cursivePlugBtn) {
    cursivePlugBtn.addEventListener("click", () => {
      cursivePlugFrame = !cursivePlugFrame;
      syncCursiveTesterText();
      setFontPreviewMode("cursive");
    });
  }
  if (cursiveSs01Btn) {
    cursiveSs01Btn.addEventListener("click", () => {
      cursiveSs01 = !cursiveSs01;
      if (cursiveSs01 && fontTestInput) {
        fontTestInput.value = fontTestInput.value.toUpperCase();
      } else {
        syncCursiveTesterText();
      }
      setFontPreviewMode("cursive");
    });
  }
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
      if (fromParam) {
        next.searchParams.set("from", fromParam);
      } else {
        next.searchParams.delete("from");
      }
      if (isCursive) {
        next.searchParams.set("style", "cursive");
      } else {
        next.searchParams.delete("style");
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
    if (styleBtn) {
      styleBtn.textContent = isCursive ? "Style: Cursive" : "Style: Block";
      styleBtn.classList.toggle("active", isCursive);
    }
    paletteBtn.textContent = "Bulbs: " + PALETTES[paletteIdx].label;
    pullBtn.textContent = untanglePct >= 98 ? "Re-Tangle" : "Pull Taut";
    if (cardUntangleBtn) {
      cardUntangleBtn.textContent = untanglePct >= 98 ? "Re-Tangle Card" : "Pull Taut to Read";
    }

    const tangleShown = Math.round(100 - untanglePct);
    if (isCursive) {
      if (mode === "split") {
        statusNote.textContent = "YEOMAN SINGLE CORD · " + lastTopCrossings + " KNOT CROSSINGS vs. " + lastBotCrossings + " CALLIGRAPHIC LOOPS";
      } else if (mode === "tangled") {
        statusNote.textContent = "Yeoman Working Bight · " + Math.round(untanglePct) + "% cleared · " + lastSingleCrossings + " wire crossings";
      } else {
        statusNote.textContent = "02 · CURSIVE SINGLE CORD (100%) · " + lastSingleCrossings + " calligraphic loops";
      }
    } else if (mode === "split") {
      statusNote.textContent = "01 · TANGLED (" + tangleShown + "% knot) vs. 02 · UNTANGLED (100%)";
    } else if (mode === "tangled") {
      statusNote.textContent = "Drag right to Untangle · " + Math.round(untanglePct) + "% untangled";
    } else {
      statusNote.textContent = "02 · UNTANGLED (100%) - " + PALETTES[paletteIdx].label;
    }
  }

  function catmullRomSpline(ctrlPts, stepsPerSeg) {
    if (ctrlPts.length < 2) return ctrlPts.slice();
    const steps = stepsPerSeg || 7;
    const ext = [ctrlPts[0]].concat(ctrlPts, [ctrlPts[ctrlPts.length - 1]]);
    const out = [];
    for (let i = 1; i < ext.length - 2; i++) {
      const p0 = ext[i - 1];
      const p1 = ext[i];
      const p2 = ext[i + 1];
      const p3 = ext[i + 2];
      for (let s = 0; s < steps; s++) {
        const t = s / steps;
        const t2 = t * t;
        const t3 = t2 * t;
        const x = 0.5 * ((2 * p1.x) + (-p0.x + p2.x) * t + (2 * p0.x - 5 * p1.x + 4 * p2.x - p3.x) * t2 + (-p0.x + 3 * p1.x - 3 * p2.x + p3.x) * t3);
        const y = 0.5 * ((2 * p1.y) + (-p0.y + p2.y) * t + (2 * p0.y - 5 * p1.y + 4 * p2.y - p3.y) * t2 + (-p0.y + 3 * p1.y - 3 * p2.y + p3.y) * t3);
        out.push({ x: x, y: y, charIdx: p1.charIdx });
      }
    }
    const last = ctrlPts[ctrlPts.length - 1];
    out.push({ x: last.x, y: last.y, charIdx: last.charIdx });
    return out;
  }

  function resampleTaggedPolyline(pts, step) {
    if (pts.length < 2) return pts.slice();
    const out = [];
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i];
      const b = pts[i + 1];
      const len = Math.hypot(b.x - a.x, b.y - a.y);
      const count = Math.max(1, Math.round(len / step));
      for (let j = 0; j < count; j++) {
        const t = j / count;
        out.push({
          x: a.x + (b.x - a.x) * t,
          y: a.y + (b.y - a.y) * t,
          charIdx: t < 0.5 ? a.charIdx : b.charIdx
        });
      }
    }
    const last = pts[pts.length - 1];
    out.push({ x: last.x, y: last.y, charIdx: last.charIdx });
    const total = Math.max(1, out.length - 1);
    for (let k = 0; k < out.length; k++) {
      out[k].sFrac = k / total;
    }
    return out;
  }

  function buildCursiveCordGeometry(clean, startX, startY, charW, charH, sampleStep) {
    const chars = clean.split("");
    const ctrl = [];
    const accents = [];
    let prevHi = false;
    let cx = startX;

    chars.forEach((upCh, ci) => {
      const ch = upCh.toLowerCase();
      if (ch === " ") {
        if (ctrl.length > 0) {
          const prev = ctrl[ctrl.length - 1];
          const midX = cx + charW * 0.28;
          ctrl.push({ x: midX, y: startY + charH * 0.96, charIdx: prev.charIdx });
          ctrl.push({ x: cx + charW * 0.56, y: startY + charH * 0.76, charIdx: Math.min(chars.length - 1, ci + 1) });
        }
        cx += charW * 0.56;
        prevHi = false;
        return;
      }
      const cg = CURSIVE_GLYPHS[ch];
      if (cg) {
        const raw = cg.main.map((p) => [p[0], p[1]]);
        if (prevHi) raw[0][1] = 0.46;
        raw.forEach((pair, idx) => {
          if (idx === 0 && ctrl.length > 0) return;
          ctrl.push({ x: cx + pair[0] * charW, y: startY + pair[1] * charH, charIdx: ci });
        });
        const approxS = ci / Math.max(1, chars.length - 1);
        if (cg.dot) {
          accents.push({
            type: "dot",
            pt: { x: cx + cg.dot[0] * charW, y: startY + cg.dot[1] * charH },
            charIdx: ci,
            sFrac: approxS
          });
        }
        if (cg.bar) {
          accents.push({
            type: "bar",
            pts: resamplePolyline(cg.bar.map((bp) => ({ x: cx + bp[0] * charW, y: startY + bp[1] * charH })), sampleStep),
            charIdx: ci,
            sFrac: approxS
          });
        }
        prevHi = cg.hi;
        cx += charW;
      } else {
        const bg = GLYPHS[upCh] || GLYPHS["O"];
        const flat = bg[0];
        flat.forEach((pair, idx) => {
          if (idx === 0 && ctrl.length > 0) {
            ctrl.push({ x: cx + pair[0] * charW, y: startY + pair[1] * charH, charIdx: ci });
          } else {
            ctrl.push({ x: cx + pair[0] * charW, y: startY + pair[1] * charH, charIdx: ci });
          }
        });
        ctrl.push({ x: cx + charW, y: startY + 0.74 * charH, charIdx: ci });
        prevHi = false;
        cx += charW;
      }
    });

    const smooth = catmullRomSpline(ctrl, 8);
    const dense = resampleTaggedPolyline(smooth, sampleStep || 4.2);
    return { mainPts: dense, accents: accents };
  }

  function segIntersection(a1, a2, b1, b2) {
    const minAx = Math.min(a1.x, a2.x), maxAx = Math.max(a1.x, a2.x);
    const minBx = Math.min(b1.x, b2.x), maxBx = Math.max(b1.x, b2.x);
    if (maxAx < minBx || maxBx < minAx) return null;
    const minAy = Math.min(a1.y, a2.y), maxAy = Math.max(a1.y, a2.y);
    const minBy = Math.min(b1.y, b2.y), maxBy = Math.max(b1.y, b2.y);
    if (maxAy < minBy || maxBy < minAy) return null;

    const dax = a2.x - a1.x, day = a2.y - a1.y;
    const dbx = b2.x - b1.x, dby = b2.y - b1.y;
    const denom = dax * dby - day * dbx;
    if (Math.abs(denom) < 1e-5) return null;
    const dx = b1.x - a1.x, dy = b1.y - a1.y;
    const t = (dx * dby - dy * dbx) / denom;
    const u = (dx * day - dy * dax) / denom;
    if (t > 0.04 && t < 0.96 && u > 0.04 && u < 0.96) {
      const len = Math.hypot(dbx, dby) || 1;
      return {
        x: a1.x + t * dax,
        y: a1.y + t * day,
        ux: dbx / len,
        uy: dby / len
      };
    }
    return null;
  }

  function drawOverCrossings(targetCtx, pts, bgCol, cordCol, lightMode) {
    if (!pts || pts.length < 10) return 0;
    const stride = 2;
    const segs = [];
    for (let i = 0; i < pts.length - stride; i += stride) {
      segs.push({ p1: pts[i], p2: pts[Math.min(pts.length - 1, i + stride)] });
    }
    const hits = [];
    for (let i = 0; i < segs.length; i++) {
      for (let j = i + 3; j < segs.length; j++) {
        const hit = segIntersection(segs[i].p1, segs[i].p2, segs[j].p1, segs[j].p2);
        if (hit) hits.push(hit);
      }
    }
    if (!hits.length) return 0;

    // Paint 3D marlinspike over-crossings: later wire j passes cleanly OVER earlier wire i
    const halfSpan = 5.2;
    hits.forEach((h) => {
      const x1 = h.x - h.ux * halfSpan;
      const y1 = h.y - h.uy * halfSpan;
      const x2 = h.x + h.ux * halfSpan;
      const y2 = h.y + h.uy * halfSpan;
      targetCtx.save();
      targetCtx.lineCap = "butt";
      targetCtx.strokeStyle = bgCol;
      targetCtx.lineWidth = 6.2;
      targetCtx.beginPath();
      targetCtx.moveTo(x1, y1);
      targetCtx.lineTo(x2, y2);
      targetCtx.stroke();

      targetCtx.lineCap = "round";
      if (!lightMode) {
        targetCtx.strokeStyle = "rgba(0,0,0,0.48)";
        targetCtx.lineWidth = 4.2;
        targetCtx.beginPath();
        targetCtx.moveTo(x1 + 0.8, y1 + 1.2);
        targetCtx.lineTo(x2 + 0.8, y2 + 1.2);
        targetCtx.stroke();
      }
      targetCtx.strokeStyle = cordCol;
      targetCtx.lineWidth = 2.85;
      targetCtx.beginPath();
      targetCtx.moveTo(x1, y1);
      targetCtx.lineTo(x2, y2);
      targetCtx.stroke();
      targetCtx.restore();
    });
    return hits.length;
  }

  function yeomanLocalTangle(sFrac, globalTangleAmt) {
    if (globalTangleAmt <= 0.001) return 0;
    if (globalTangleAmt >= 0.999) return 1;
    const u = 1 - globalTangleAmt;
    const waveW = 0.28;
    const front = u * (1 + waveW) - waveW * 0.5;
    const raw = Math.max(0, Math.min(1, (sFrac - (front - waveW * 0.5)) / waveW));
    return raw * raw * (3 - 2 * raw);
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
    const pwr = typeof b.power === "number" ? b.power : 1;
    if (pwr <= 0.08) return;
    const breath = currentHearthBreath();
    const shimmer = reducedMotion ? 1 : 0.89 + 0.11 * Math.sin(animTime * 1.6 + b.phase);
    const r = (13.5 * radiusScale) * shimmer * (0.76 + 0.34 * breath) * (0.45 + 0.55 * pwr);
    const grad = targetCtx.createRadialGradient(b.x, b.y, 0.4, b.x, b.y, r);
    const alphaMain = Math.round(170 * pwr * (0.55 + 0.45 * breath)).toString(16).padStart(2, "0");
    const alphaMid = Math.round(52 * pwr * (0.5 + 0.5 * breath)).toString(16).padStart(2, "0");
    grad.addColorStop(0, b.color + alphaMain);
    grad.addColorStop(0.45, b.color + alphaMid);
    grad.addColorStop(1, b.color + "00");
    targetCtx.fillStyle = grad;
    targetCtx.beginPath();
    targetCtx.arc(b.x, b.y, r, 0, Math.PI * 2);
    targetCtx.fill();
  }

  function drawWindowBokeh(cssW, cssH, pal, breath) {
    if (!hearthMode || pal.light) return;
    const orbColors = ["#cf724e", "#e2b574", "#72a37d"];
    BOKEH_ORBS.forEach((orb) => {
      const driftX = reducedMotion ? 0 : Math.sin(animTime * orb.speed * 6 + orb.phase) * 18;
      const driftY = reducedMotion ? 0 : Math.cos(animTime * orb.speed * 4.5 + orb.phase) * 14;
      const x = orb.xFrac * cssW + driftX;
      const y = orb.yFrac * cssH + driftY;
      const rad = orb.r * (0.9 + 0.18 * breath);
      const col = orbColors[orb.warmIdx];
      const alphaHex = Math.round((0.045 + 0.055 * breath) * 255).toString(16).padStart(2, "0");
      const grad = ctx.createRadialGradient(x, y, 0.5, x, y, rad);
      grad.addColorStop(0, col + alphaHex);
      grad.addColorStop(1, col + "00");
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(x, y, rad, 0, Math.PI * 2);
      ctx.fill();
    });
  }

  function drawBakelitePlug(boxX, boxY, boxH, cordStart, pal) {
    const px = boxX + 16;
    const py = boxY + boxH * 0.5 + 8;
    const plugOffset = pluggedIn ? 10 : 26;
    const plugX = px + plugOffset;
    const tailX = plugX + 20;
    const tailY = py;

    // Lead spruce wire sweeping from Bakelite plug tail into first letter
    if (cordStart) {
      ctx.save();
      ctx.strokeStyle = pal.cord;
      ctx.lineWidth = 2.4;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.moveTo(tailX, tailY);
      const ctrlX = tailX + (cordStart.x - tailX) * 0.42;
      const ctrlY = Math.max(tailY, cordStart.y) + 22;
      ctx.quadraticCurveTo(ctrlX, ctrlY, cordStart.x, cordStart.y);
      ctx.stroke();
      ctx.restore();
    }

    // Recessed brass wall outlet plate
    ctx.save();
    ctx.fillStyle = pal.light ? "#c8b8a4" : "#2f2620";
    ctx.strokeStyle = pal.light ? "#8f7040" : "#6c5638";
    ctx.lineWidth = 1.2;
    ctx.fillRect(px - 6, py - 18, 16, 36);
    ctx.strokeRect(px - 6, py - 18, 16, 36);
    // Twin dark outlet slots
    ctx.fillStyle = "#110f0d";
    ctx.fillRect(px + 2, py - 8, 5, 3);
    ctx.fillRect(px + 2, py + 5, 5, 3);

    // Exposed twin brass prongs when unplugged
    if (!pluggedIn) {
      ctx.fillStyle = "#d6ad5c";
      ctx.fillRect(plugX - 10, py - 7, 10, 3);
      ctx.fillRect(plugX - 10, py + 4, 10, 3);
    }

    // 1950s dark Bakelite plug body
    ctx.fillStyle = pal.light ? "#2d2521" : "#181412";
    ctx.strokeStyle = pluggedIn ? "#d6ad5c" : "#6c5f52";
    ctx.lineWidth = 1.2;
    ctx.fillRect(plugX, py - 11, 20, 22);
    ctx.strokeRect(plugX, py - 11, 20, 22);
    // Subtle grip ridges
    ctx.fillStyle = pluggedIn ? "#a89c8e" : "#5c5248";
    ctx.fillRect(plugX + 6, py - 7, 2, 14);
    ctx.fillRect(plugX + 11, py - 7, 2, 14);

    // Quiet status label underneath
    ctx.font = "500 9px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = pluggedIn ? (pal.light ? "#1e4432" : "#d6ad5c") : pal.labelMuted;
    ctx.fillText(pluggedIn ? "PLUGGED" : "UNPLUGGED", px - 6, py + 31);
    ctx.restore();

    plugHitBox = { x: boxX + 4, y: py - 24, w: 62, h: 62 };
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

  function drawCordAndBulbs(word, boxX, boxY, boxW, boxH, tangleAmt, bandKey, showPlug) {
    const pal = PALETTES[paletteIdx];
    const colors = activeColors();
    const clean = (word || "MERRY").toUpperCase().replace(/[^A-Z0-9!?& ]/g, "").trim() || "MERRY";
    const chars = clean.split("");
    const n = chars.length;

    const compactStage = boxW < 440;
    const leftReserve = showPlug ? (compactStage ? 46 : 58) : 20;
    const rightReserve = compactStage ? 14 : 24;
    const availW = Math.max(80, boxW - leftReserve - rightReserve);

    function softBound(val, minV, maxV, knee) {
      const span = maxV - minV;
      if (span <= knee * 2.2) return Math.max(minV, Math.min(maxV, val));
      if (val < minV + knee) {
        const d = (minV + knee - val) / knee;
        return (minV + knee) - knee * Math.tanh(d);
      }
      if (val > maxV - knee) {
        const d = (val - (maxV - knee)) / knee;
        return (maxV - knee) + knee * Math.tanh(d);
      }
      return val;
    }

    const vScale = Math.min(1, boxH / 250);
    const hScale = Math.min(1, boxW / 620);

    if (isCursive) {
      // Connected single-cord cursive layout (0 inter-letter gap; spaces advance 0.56 * charW)
      let unitSpan = 0;
      chars.forEach((ch) => { unitSpan += (ch === " " ? 0.56 : 1.0); });
      const maxCharH = Math.min(boxH * 0.48, 108);
      const fitCharW = availW / Math.max(1, unitSpan);
      const charW = Math.min(maxCharH * 0.78, fitCharW);
      const charH = Math.min(maxCharH, charW / 0.68);
      const totalW = unitSpan * charW;
      const startX = boxX + leftReserve + (availW - totalW) * 0.5;
      const startY = boxY + (boxH - charH * 1.06) * 0.5 + 8;
      const bulbScale = Math.max(0.50, Math.min(0.95, charW / 50));
      const bulbStep = charW < 24 ? 5 : (charW < 38 ? 4 : 3);

      const cordGeo = buildCursiveCordGeometry(clean, startX, startY, charW, charH, 4.2);

      function warpCursivePt(p, idx) {
        const locT = yeomanLocalTangle(p.sFrac, tangleAmt);
        if (locT <= 0.001) return { x: p.x, y: p.y, charIdx: p.charIdx, sFrac: p.sFrac, locT: 0 };
        const centerX = boxX + boxW * 0.52;
        const centerY = boxY + boxH * 0.5 + 10;
        const phase = p.sFrac * 34.0 + idx * 0.21;
        const coil = Math.sin(phase) * 32 * locT * (0.65 + 0.35 * hScale);
        const loopY = Math.cos(phase * 0.82 + 1.4) * 26 * locT * vScale;
        const braidX = Math.sin(p.sFrac * 88.0) * 11 * locT * (0.7 + 0.3 * hScale);
        const braidY = Math.cos(p.sFrac * 74.0) * 11 * locT * vScale;
        const pull = Math.pow(locT, 1.3) * 0.34;
        const tx = p.x + (centerX - p.x) * pull + coil + braidX;
        const ty = p.y + (centerY - p.y) * pull * 0.58 + loopY + braidY;
        return {
          x: softBound(tx, boxX + 16, boxX + boxW - 16, 22),
          y: softBound(ty, boxY + 28, boxY + boxH - 14, 18),
          charIdx: p.charIdx,
          sFrac: p.sFrac,
          locT: locT
        };
      }

      const warpedMain = cordGeo.mainPts.map((p, idx) => warpCursivePt(p, idx));
      const firstCordPt = warpedMain.length > 0 ? warpedMain[0] : null;

      // Draw continuous single-cord casing shadow + wire + ply highlight
      if (warpedMain.length > 1) {
        ctx.save();
        ctx.lineCap = "round";
        ctx.lineJoin = "round";
        if (!pal.light) {
          ctx.strokeStyle = "rgba(0,0,0,0.44)";
          ctx.lineWidth = 4.2;
          ctx.beginPath();
          warpedMain.forEach((pt, idx) => (idx === 0 ? ctx.moveTo(pt.x + 1, pt.y + 1.6) : ctx.lineTo(pt.x + 1, pt.y + 1.6)));
          ctx.stroke();
        }
        ctx.strokeStyle = pal.cord;
        ctx.lineWidth = 2.85;
        ctx.beginPath();
        warpedMain.forEach((pt, idx) => (idx === 0 ? ctx.moveTo(pt.x, pt.y) : ctx.lineTo(pt.x, pt.y)));
        ctx.stroke();

        ctx.strokeStyle = pal.light ? "rgba(30, 68, 50, 0.18)" : "rgba(140, 178, 148, 0.34)";
        ctx.lineWidth = 0.9;
        ctx.setLineDash([4, 5]);
        ctx.stroke();
        ctx.restore();
      }

      const crossingsCount = drawOverCrossings(ctx, warpedMain, pal.bg, pal.cord, pal.light);
      if (bandKey === "top") lastTopCrossings = crossingsCount;
      else if (bandKey === "bot") lastBotCrossings = crossingsCount;
      else lastSingleCrossings = crossingsCount;

      const bulbs = [];
      for (let i = 0; i < warpedMain.length; i += bulbStep) {
        const p = warpedMain[i];
        const prev = warpedMain[Math.max(0, i - 1)];
        const next = warpedMain[Math.min(warpedMain.length - 1, i + 1)];
        const ang = Math.atan2(next.y - prev.y, next.x - prev.x);
        const charKey = bandKey + ":" + p.charIdx;
        const bKey = charKey + ":0:" + i;
        const charBroken = brokenChars.has(charKey);
        const isLoose = looseBulbs.has(bKey);
        const isShunted = kintsugiShunts.has(bKey);
        const isSpark = p.charIdx === playCharIdx;
        const charPower = Math.max(0, Math.min(1, powerLevel * 1.45 - (p.charIdx / Math.max(1, n)) * 0.45));
        bulbs.push({
          x: p.x,
          y: p.y,
          ang: ang + (p.locT > 0.01 ? (hash(i * 19 + 7) - 0.5) * 1.7 * p.locT : 0),
          color: (isShunted || isSpark) ? "#f0c97a" : colors[(bulbs.length + p.charIdx) % colors.length],
          phase: hash(i * 31 + 3) * Math.PI * 2,
          bKey: bKey,
          charKey: charKey,
          isJumper: false,
          charBroken: charBroken,
          isLoose: isLoose,
          isShunted: isShunted,
          isSpark: isSpark,
          power: isSpark ? 1 : charPower
        });
      }

      // Draw cursive accents (t/x crossbars and i/j spark bulbs) warped by their local Yeoman front
      cordGeo.accents.forEach((acc, ai) => {
        if (acc.type === "dot") {
          const wp = warpCursivePt({ x: acc.pt.x, y: acc.pt.y, charIdx: acc.charIdx, sFrac: acc.sFrac }, 500 + ai * 7);
          const charKey = bandKey + ":" + acc.charIdx;
          const bKey = charKey + ":dot:" + ai;
          bulbs.push({
            x: wp.x,
            y: wp.y,
            ang: -Math.PI * 0.5,
            color: "#f0c97a",
            phase: ai * 1.7,
            bKey: bKey,
            charKey: charKey,
            isJumper: false,
            charBroken: brokenChars.has(charKey),
            isLoose: looseBulbs.has(bKey),
            isShunted: kintsugiShunts.has(bKey),
            isSpark: acc.charIdx === playCharIdx,
            power: acc.charIdx === playCharIdx ? 1 : Math.max(0, Math.min(1, powerLevel * 1.45 - (acc.charIdx / Math.max(1, n)) * 0.45))
          });
        } else if (acc.type === "bar") {
          const wBar = acc.pts.map((bp, bi) => warpCursivePt({ x: bp.x, y: bp.y, charIdx: acc.charIdx, sFrac: acc.sFrac }, 600 + ai * 11 + bi));
          ctx.save();
          ctx.lineCap = "round";
          ctx.strokeStyle = pal.cord;
          ctx.lineWidth = 2.4;
          ctx.beginPath();
          wBar.forEach((pt, idx) => (idx === 0 ? ctx.moveTo(pt.x, pt.y) : ctx.lineTo(pt.x, pt.y)));
          ctx.stroke();
          ctx.restore();
          const midB = wBar[Math.floor(wBar.length * 0.5)];
          if (midB) {
            const charKey = bandKey + ":" + acc.charIdx;
            const bKey = charKey + ":bar:" + ai;
            bulbs.push({
              x: midB.x,
              y: midB.y,
              ang: 0,
              color: colors[(bulbs.length + ai) % colors.length],
              phase: ai * 2.3,
              bKey: bKey,
              charKey: charKey,
              isJumper: false,
              charBroken: brokenChars.has(charKey),
              isLoose: looseBulbs.has(bKey),
              isShunted: kintsugiShunts.has(bKey),
              isSpark: acc.charIdx === playCharIdx,
              power: acc.charIdx === playCharIdx ? 1 : Math.max(0, Math.min(1, powerLevel * 1.45 - (acc.charIdx / Math.max(1, n)) * 0.45))
            });
          }
        }
      });

      if (showPlug) {
        drawBakelitePlug(boxX, boxY, boxH, firstCordPt, pal);
      }

      // Spun-brass Yeoman Working-Bight Shuttle collar riding the live untangling frontier
      if (tangleAmt > 0.025 && tangleAmt < 0.975 && warpedMain.length > 2) {
        const u = 1 - tangleAmt;
        const bightIdx = Math.max(0, Math.min(warpedMain.length - 1, Math.round(u * (warpedMain.length - 1))));
        const bp = warpedMain[bightIdx];
        ctx.save();
        ctx.strokeStyle = "#d6ad5c";
        ctx.fillStyle = "rgba(214, 173, 92, 0.18)";
        ctx.lineWidth = 1.8;
        ctx.beginPath();
        ctx.arc(bp.x, bp.y, 11, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.restore();
      }

      bulbs.forEach((b) => {
        if (!b.charBroken) {
          drawBulb(ctx, b, (b.isSpark ? 1.55 : 1) * bulbScale);
        }
      });
      bulbs.forEach((b) => {
        if (b.charBroken || b.power <= 0.08) {
          const s = bulbScale;
          ctx.save();
          ctx.translate(b.x, b.y);
          ctx.rotate(b.ang + Math.PI * 0.5);
          ctx.fillStyle = "#5c4d35";
          ctx.fillRect(-2 * s, -1.3 * s, 4 * s, 2.6 * s);
          ctx.fillStyle = pal.light ? "#cfc5b6" : "#262b30";
          ctx.beginPath();
          ctx.ellipse(0, -4.8 * s, 2.7 * s, 3.9 * s, 0, 0, Math.PI * 2);
          ctx.fill();
          ctx.strokeStyle = "#5f554a";
          ctx.lineWidth = 0.7;
          ctx.stroke();
          ctx.restore();
        } else {
          drawBulbGlass(ctx, b, bulbScale);
          if (b.isShunted) {
            ctx.save();
            ctx.strokeStyle = "#d6ad5c";
            ctx.lineWidth = 2 * bulbScale;
            ctx.beginPath();
            ctx.arc(b.x, b.y, 7.5 * bulbScale, 0, Math.PI * 2);
            ctx.stroke();
            ctx.restore();
          }
        }
        stageHitBulbs.push({ x: b.x, y: b.y, r: Math.max(9, 12 * bulbScale), key: b.bKey, charKey: b.charKey, isJumper: false });
      });
      return;
    }

    const gapRatio = n >= 10 ? 0.24 : 0.30;
    const maxCharH = Math.min(boxH * 0.56, 118);
    const fitCharW = availW / Math.max(1, n + Math.max(0, n - 1) * gapRatio);
    const charW = Math.min(maxCharH * 0.68, fitCharW);
    const charH = Math.min(maxCharH, charW / 0.66);
    const gap = Math.min(charW * gapRatio, 26);
    const totalW = n * charW + Math.max(0, n - 1) * gap;
    const startX = boxX + leftReserve + (availW - totalW) * 0.5;
    const startY = boxY + (boxH - charH) * 0.5 + 10;
    const bulbScale = Math.max(0.52, Math.min(1.0, charW / 44));
    const bulbStep = charW < 22 ? 5 : (charW < 34 ? 4 : 3);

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
          strokesWorld.push({ pts: jumper, isJumper: true, seed: seedIdx++, charIdx: ci, strokeIdx: -1 });
        }

        strokesWorld.push({ pts: dense, isJumper: false, seed: seedIdx++, charIdx: ci, strokeIdx: si });
        prevEnd = dense[dense.length - 1];
      });
    });

    function warpPoint(p, seed, idx) {
      if (tangleAmt <= 0.001) return p;
      const centerX = boxX + boxW * 0.5;
      const centerY = boxY + boxH * 0.5 + 10;
      const phase = seed * 1.9 + idx * 0.42;
      const coil = Math.sin(phase) * (20 + hash(seed) * 18) * tangleAmt * (0.65 + 0.35 * hScale);
      const loopY = Math.cos(phase * 0.85 + seed * 0.7) * (16 + hash(seed + 11) * 16) * tangleAmt * vScale;
      const snagX = Math.sin(idx * 0.9 + seed * 3.1) * 9 * tangleAmt * (0.7 + 0.3 * hScale);
      const snagY = Math.cos(idx * 1.1 + seed * 2.3) * 9 * tangleAmt * vScale;
      const pull = Math.pow(tangleAmt, 1.35) * 0.36;
      const tx = p.x + (centerX - p.x) * pull + coil + snagX;
      const ty = p.y + (centerY - p.y) * pull * 0.62 + loopY + snagY;
      return {
        x: softBound(tx, boxX + 16, boxX + boxW - 16, 22),
        y: softBound(ty, boxY + 28, boxY + boxH - 14, 18)
      };
    }

    if (tangleAmt > 0.15) {
      const extraLoops = Math.round(3 + tangleAmt * 5);
      for (let l = 0; l < extraLoops; l++) {
        const loopPts = [];
        const lx = boxX + boxW * (0.22 + 0.56 * hash(l * 7.3 + 3));
        const ly = boxY + boxH * (0.36 + 0.32 * hash(l * 5.1 + 9));
        const rx = (30 + hash(l * 3.7) * 58) * tangleAmt * (0.6 + 0.4 * hScale);
        const ry = (14 + hash(l * 2.9) * 26) * tangleAmt * vScale;
        const rot = (hash(l * 11.3) - 0.5) * Math.PI;
        const segs = 28;
        for (let k = 0; k <= segs; k++) {
          const a = (k / segs) * Math.PI * 2;
          const u = Math.cos(a) * rx;
          const v = Math.sin(a * (l % 2 === 0 ? 1 : 2)) * ry;
          loopPts.push({
            x: softBound(lx + u * Math.cos(rot) - v * Math.sin(rot), boxX + 16, boxX + boxW - 16, 22),
            y: softBound(ly + u * Math.sin(rot) + v * Math.cos(rot), boxY + 28, boxY + boxH - 14, 18)
          });
        }
        ctx.save();
        ctx.lineCap = "round";
        ctx.lineJoin = "round";
        ctx.globalAlpha = 0.78;
        ctx.strokeStyle = pal.cord;
        ctx.lineWidth = 2.6;
        ctx.beginPath();
        loopPts.forEach((pt, idx) => (idx === 0 ? ctx.moveTo(pt.x, pt.y) : ctx.lineTo(pt.x, pt.y)));
        ctx.stroke();
        ctx.globalAlpha = 0.26;
        ctx.strokeStyle = pal.labelFg;
        ctx.lineWidth = 0.9;
        ctx.stroke();
        ctx.restore();
      }
    }

    const bulbs = [];
    let firstCordPt = null;
    strokesWorld.forEach((st) => {
      const warped = st.pts.map((p, idx) => warpPoint(p, st.seed, idx));
      if (!firstCordPt && warped.length > 0 && !st.isJumper) {
        firstCordPt = warped[0];
      }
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

      for (let i = 0; i < warped.length; i += bulbStep) {
        const p = warped[i];
        const prev = warped[Math.max(0, i - 1)];
        const next = warped[Math.min(warped.length - 1, i + 1)];
        const ang = Math.atan2(next.y - prev.y, next.x - prev.x);
        const charKey = bandKey + ":" + st.charIdx;
        const bKey = charKey + ":" + st.strokeIdx + ":" + i;
        const charBroken = brokenChars.has(charKey);
        const isLoose = looseBulbs.has(bKey);
        const isShunted = kintsugiShunts.has(bKey);
        const isSpark = st.charIdx === playCharIdx;
        const charPower = Math.max(0, Math.min(1, powerLevel * 1.45 - (st.charIdx / Math.max(1, n)) * 0.45));
        bulbs.push({
          x: p.x,
          y: p.y,
          ang: ang + (tangleAmt > 0.01 ? (hash(st.seed * 19 + i) - 0.5) * 1.9 * tangleAmt : 0),
          color: (isShunted || isSpark) ? "#f0c97a" : colors[(bulbs.length + st.seed) % colors.length],
          phase: hash(st.seed * 31 + i) * Math.PI * 2,
          bKey: bKey,
          charKey: charKey,
          isJumper: st.isJumper,
          charBroken: charBroken,
          isLoose: isLoose,
          isShunted: isShunted,
          isSpark: isSpark,
          power: isSpark ? 1 : charPower
        });
      }
    });

    if (showPlug) {
      drawBakelitePlug(boxX, boxY, boxH, firstCordPt, pal);
    }

    bulbs.forEach((b) => {
      if (!b.charBroken) {
        drawBulb(ctx, b, (b.isSpark ? 1.55 : 1) * bulbScale);
      }
    });
    bulbs.forEach((b) => {
      if (b.charBroken || b.power <= 0.08) {
        // Dark unlit glass bulb on broken 1950s series circuit or unplugged strand
        const s = bulbScale;
        ctx.save();
        ctx.translate(b.x, b.y);
        ctx.rotate(b.ang + Math.PI * 0.5);
        ctx.fillStyle = "#5c4d35";
        ctx.fillRect(-2 * s, -1.3 * s, 4 * s, 2.6 * s);
        ctx.fillStyle = pal.light ? "#cfc5b6" : "#262b30";
        ctx.beginPath();
        ctx.ellipse(0, -4.8 * s, 2.7 * s, 3.9 * s, 0, 0, Math.PI * 2);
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
          ctx.arc(b.x, b.y, 9 * bulbScale, 0, Math.PI * 2);
          ctx.stroke();
          if (isGiftMode && giftAct === 2.5) {
            ctx.fillStyle = "#d6ad5c";
            ctx.font = "600 9px ui-monospace, SFMono-Regular, Menlo, monospace";
            ctx.fillText("TAP TO REPAIR", b.x - 34, b.y + 20);
          }
          ctx.restore();
        }
      } else {
        drawBulbGlass(ctx, b, bulbScale);
        if (b.isShunted) {
          // Kintsugi 24k gold brass crimp collar bridging the repaired filament
          ctx.save();
          ctx.strokeStyle = "#d6ad5c";
          ctx.lineWidth = 2 * bulbScale;
          ctx.beginPath();
          ctx.arc(b.x, b.y, 7.5 * bulbScale, 0, Math.PI * 2);
          ctx.stroke();
          ctx.restore();
        }
        if (b.isSpark) {
          ctx.save();
          ctx.strokeStyle = "rgba(240, 201, 122, 0.65)";
          ctx.lineWidth = 1.5;
          ctx.beginPath();
          ctx.arc(b.x, b.y, 9 * bulbScale, 0, Math.PI * 2);
          ctx.stroke();
          ctx.restore();
        }
      }
      stageHitBulbs.push({ x: b.x, y: b.y, r: Math.max(9, 12 * bulbScale), key: b.bKey, charKey: b.charKey, isJumper: b.isJumper });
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
    drawWindowBokeh(cssW, cssH, pal, currentHearthBreath());

    const word = wordInput.value || "MERRY";
    const tangleAmt = (100 - untanglePct) / 100;
    const tangleShown = Math.round(100 - untanglePct);
    stageHitBulbs = [];
    plugHitBox = null;

    if (mode === "split") {
      const halfH = Math.floor(cssH / 2);
      drawCordAndBulbs(word, 0, 0, cssW, halfH, tangleAmt, "top", false);
      drawBandLabel(
        "01 · TANGLED",
        isCursive ? ("YEOMAN BIGHT (" + lastTopCrossings + " CROSSINGS)") : ("ATTIC KNOT (" + tangleShown + "%)"),
        0, 0, cssW
      );

      ctx.strokeStyle = pal.divider;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(0, halfH + 0.5);
      ctx.lineTo(cssW, halfH + 0.5);
      ctx.stroke();

      drawCordAndBulbs(word, 0, halfH, cssW, cssH - halfH, 0, "bot", true);
      drawBandLabel(
        "02 · UNTANGLED",
        isCursive ? ("SINGLE CURSIVE CORD (" + lastBotCrossings + " LOOPS)") : "MONOLINE GLYPHS (100%)",
        0, halfH, cssW
      );
    } else if (mode === "tangled") {
      drawCordAndBulbs(word, 0, 0, cssW, cssH, tangleAmt, "single", true);
      drawBandLabel(
        isCursive ? "01 · YEOMAN ZIPPER" : "01 · MORPH",
        isCursive ? (Math.round(untanglePct) + "% CLEARED · " + lastSingleCrossings + " CROSSINGS") : (Math.round(untanglePct) + "% UNTANGLED"),
        0, 0, cssW
      );
    } else {
      drawCordAndBulbs(word, 0, 0, cssW, cssH, 0, "single", true);
      drawBandLabel(
        isCursive ? "02 · CURSIVE WIRE" : "02 · UNTANGLED",
        pal.label.toUpperCase(),
        0, 0, cssW
      );
    }
    if (isCursive) syncControls();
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
      const cg = isCursive ? CURSIVE_GLYPHS[ch.toLowerCase()] : null;
      const bulbs = [];

      if (cg) {
        const ctrl = cg.main.map(([px, py]) => ({ x: ox - 3 + px * (gw + 6), y: oy + py * gh, charIdx: 0 }));
        const dense = resampleTaggedPolyline(catmullRomSpline(ctrl, 6), 4.6);
        alphaCtx.save();
        alphaCtx.lineCap = "round";
        alphaCtx.lineJoin = "round";
        alphaCtx.strokeStyle = pal.cord;
        alphaCtx.lineWidth = 1.9;
        alphaCtx.beginPath();
        dense.forEach((pt, pi) => (pi === 0 ? alphaCtx.moveTo(pt.x, pt.y) : alphaCtx.lineTo(pt.x, pt.y)));
        alphaCtx.stroke();
        if (cg.bar) {
          alphaCtx.beginPath();
          alphaCtx.moveTo(ox + cg.bar[0][0] * gw, oy + cg.bar[0][1] * gh);
          alphaCtx.lineTo(ox + cg.bar[1][0] * gw, oy + cg.bar[1][1] * gh);
          alphaCtx.stroke();
        }
        alphaCtx.restore();
        for (let i = 0; i < dense.length; i += 2) {
          const p = dense[i];
          const prev = dense[Math.max(0, i - 1)];
          const next = dense[Math.min(dense.length - 1, i + 1)];
          bulbs.push({
            x: p.x,
            y: p.y,
            ang: Math.atan2(next.y - prev.y, next.x - prev.x),
            color: colors[(idx + bulbs.length) % colors.length],
            phase: hash(idx * 7 + i) * Math.PI * 2
          });
        }
        if (cg.dot) {
          bulbs.push({ x: ox + cg.dot[0] * gw, y: oy + cg.dot[1] * gh, ang: -Math.PI * 0.5, color: "#f0c97a", phase: idx });
        }
      } else {
        const glyph = GLYPHS[ch];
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
      }

      bulbs.forEach((b) => drawBulb(alphaCtx, b, 0.5));
      bulbs.forEach((b) => drawBulbGlass(alphaCtx, b, 0.52));

      alphaCtx.font = "500 11px ui-monospace, SFMono-Regular, Menlo, monospace";
      alphaCtx.fillStyle = pal.labelMuted;
      alphaCtx.fillText(cg ? ch.toLowerCase() : ch, x + 7, y + cellH - 6);
    });
  }

  function renderAll() {
    renderMain();
    renderAlphabet();
  }

  function tick(ts) {
    animTime = ts * 0.001;

    const targetPower = pluggedIn ? 1 : 0;
    if (reducedMotion) {
      powerLevel = targetPower;
    } else if (powerLevel < targetPower) {
      powerLevel = Math.min(1, powerLevel + 0.035);
    } else if (powerLevel > targetPower) {
      powerLevel = Math.max(0, powerLevel - 0.045);
    }

    if (springAnim) {
      const elapsed = Math.max(0, (ts - springAnim.startTs) / springAnim.duration);
      if (elapsed >= 1) {
        const endTo = springAnim.to;
        untanglePct = endTo;
        springAnim = null;
        syncControls();
        if (endTo >= 100) {
          playRevealChord();
          advanceGiftActAfterUntangle();
        }
      } else {
        // Gentle ease-out cubic
        const t = elapsed;
        const ease = 1 - Math.pow(1 - t, 3);
        untanglePct = springAnim.from + (springAnim.to - springAnim.from) * ease;
        syncControls();
      }
    }

    renderAll();
    if (!reducedMotion || springAnim || Math.abs(powerLevel - targetPower) > 0.005) {
      requestAnimationFrame(tick);
    }
  }

  function startPullAnimation(targetPct) {
    if (reducedMotion) {
      untanglePct = targetPct;
      syncControls();
      if (targetPct >= 100) {
        playRevealChord();
        advanceGiftActAfterUntangle();
      }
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
      if (soundOn) {
        playVintageClick(true);
      } else {
        if (playTimer !== null) stopStrandPlayback();
        if (audioCtx && audioCtx.state === "running") audioCtx.suspend().catch(() => {});
      }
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

  if (hearthBtn) {
    hearthBtn.addEventListener("click", () => {
      hearthMode = !hearthMode;
      syncHearthButtons();
      renderMain();
    });
  }

  if (giftHearthBtn) {
    giftHearthBtn.addEventListener("click", () => {
      hearthMode = !hearthMode;
      syncHearthButtons();
      renderMain();
    });
  }

  if (playStrandBtn) {
    playStrandBtn.addEventListener("click", startStrandPlayback);
  }

  if (giftPlayBtn) {
    giftPlayBtn.addEventListener("click", startStrandPlayback);
  }

  if (inspireBtn) {
    inspireBtn.addEventListener("click", () => {
      inspireIdx = (inspireIdx + 1) % INSPIRE_WORDS.length;
      const nextWord = INSPIRE_WORDS[inspireIdx];
      wordInput.value = nextWord;
      prevWordLen = nextWord.length;
      if (fontTestInput) fontTestInput.value = nextWord;
      syncUrl();
      playLetterChime(nextWord[0]);
      renderMain();
    });
  }

  const LETTERPRESS_INKS = ["#b63e2e", "#c96844", "#286646", "#356282", "#c48a2c"];

  function drawLetterpressRosette(pCtx, rx, ry, isLight) {
    const light = isLight !== false;
    pCtx.save();
    pCtx.fillStyle = light ? "#f7f1e6" : "#2b211b";
    pCtx.strokeStyle = light ? "#7d5f32" : "#d6ad5c";
    pCtx.lineWidth = 1.2;
    pCtx.beginPath();
    pCtx.arc(rx, ry, 6.2, 0, Math.PI * 2);
    pCtx.fill();
    pCtx.stroke();
    pCtx.fillStyle = light ? "#1b4332" : "#d6ad5c";
    pCtx.beginPath();
    pCtx.arc(rx, ry, 2.3, 0, Math.PI * 2);
    pCtx.fill();
    pCtx.restore();
  }

  function drawLetterpressBulb(pCtx, b, s, showRays) {
    pCtx.save();
    pCtx.translate(b.x, b.y);
    pCtx.rotate(b.ang + Math.PI * 0.5);

    // Subtle letterpress ink aura ring + cardinal starburst filament ticks on white paper
    pCtx.save();
    pCtx.strokeStyle = b.color;
    pCtx.globalAlpha = 0.22;
    pCtx.lineWidth = 0.7;
    pCtx.beginPath();
    pCtx.arc(0, -5.0 * s, 6.4 * s, 0, Math.PI * 2);
    pCtx.stroke();
    if (showRays) {
      pCtx.globalAlpha = 0.42;
      pCtx.lineWidth = 0.65;
      const cy = -5.0 * s;
      const rIn = 7.3 * s;
      const rOut = 9.6 * s;
      for (let a = 0; a < 4; a++) {
        const th = (a * Math.PI) * 0.5 + Math.PI * 0.25;
        pCtx.beginPath();
        pCtx.moveTo(Math.cos(th) * rIn, cy + Math.sin(th) * rIn);
        pCtx.lineTo(Math.cos(th) * rOut, cy + Math.sin(th) * rOut);
        pCtx.stroke();
      }
    }
    pCtx.restore();

    // Brass screw socket with crisp keyline
    pCtx.fillStyle = "#856535";
    pCtx.strokeStyle = "#3a2a14";
    pCtx.lineWidth = 0.65;
    pCtx.beginPath();
    pCtx.rect(-2.1 * s, -1.4 * s, 4.2 * s, 2.8 * s);
    pCtx.fill();
    pCtx.stroke();

    // Glass bulb envelope with dark spruce-ink keyline so light inks hold razor edges on white cardstock
    pCtx.fillStyle = b.color;
    pCtx.strokeStyle = "#1b2e25";
    pCtx.lineWidth = 0.85;
    pCtx.beginPath();
    pCtx.ellipse(0, -5.1 * s, 3.0 * s, 4.3 * s, 0, 0, Math.PI * 2);
    pCtx.fill();
    pCtx.stroke();

    // Paper-white specular reserve catchlight & warm filament core
    pCtx.fillStyle = "#ffffff";
    pCtx.beginPath();
    pCtx.ellipse(-1.0 * s, -6.0 * s, 0.62 * s, 1.3 * s, -0.25, 0, Math.PI * 2);
    pCtx.fill();

    pCtx.fillStyle = "rgba(255, 251, 240, 0.82)";
    pCtx.beginPath();
    pCtx.ellipse(0.2 * s, -4.6 * s, 0.78 * s, 1.25 * s, 0, 0, Math.PI * 2);
    pCtx.fill();

    pCtx.restore();
  }

  function holidayMottoFor(clean) {
    if (clean === "GINGERBREAD") return "BAKED WARM, STRUNG BRIGHT & SHARED";
    if (clean === "SILENT NIGHT" || clean === "NOEL" || clean === "STARLIGHT") return "PEACE, STARLIGHT & A QUIET HEARTH";
    if (clean === "MERRY") return "WARMTH, LIGHT & GOOD COMPANY";
    return "MAY YOUR DAYS BE MERRY & BRIGHT";
  }

  function exportKeepsakePng() {
    const pal = PALETTES[paletteIdx];
    const clean = (wordInput.value || "MERRY").toUpperCase().replace(/[^A-Z0-9!?& ]/g, "").trim() || "MERRY";
    const cssW = 800;
    const cssH = 500;
    const dpr = 2;
    const off = document.createElement("canvas");
    off.width = cssW * dpr;
    off.height = cssH * dpr;
    const eCtx = off.getContext("2d");
    eCtx.setTransform(dpr, 0, 0, dpr, 0, 0);

    // Card ground + subtle warm hearth bokeh on dark editions
    eCtx.fillStyle = pal.bg;
    eCtx.fillRect(0, 0, cssW, cssH);
    if (!pal.light) {
      const orbColors = ["#cf724e", "#e2b574", "#72a37d"];
      BOKEH_ORBS.forEach((orb) => {
        const x = orb.xFrac * cssW;
        const y = orb.yFrac * cssH;
        const rad = orb.r * 1.15;
        const col = orbColors[orb.warmIdx];
        const grad = eCtx.createRadialGradient(x, y, 0.5, x, y, rad);
        grad.addColorStop(0, col + "18");
        grad.addColorStop(1, col + "00");
        eCtx.fillStyle = grad;
        eCtx.beginPath();
        eCtx.arc(x, y, rad, 0, Math.PI * 2);
        eCtx.fill();
      });
    }

    // Double-hairline archival frame
    eCtx.strokeStyle = pal.light ? "#1b4332" : pal.divider;
    eCtx.lineWidth = 2;
    eCtx.strokeRect(22, 22, cssW - 44, cssH - 44);
    eCtx.strokeStyle = pal.light ? "#c96844" : "rgba(214, 173, 92, 0.55)";
    eCtx.lineWidth = 1;
    eCtx.strokeRect(29, 29, cssW - 58, cssH - 58);

    // Centered top kicker + 7-bulb downward-catenary garland
    const kicker = fromParam
      ? ("WARM WISHES FROM " + fromParam + " \u00B7 WINTER 2026")
      : "SEASON\u2019S GREETINGS \u00B7 WINTER 2026";
    eCtx.save();
    eCtx.font = "600 12px ui-monospace, SFMono-Regular, Menlo, monospace";
    eCtx.fillStyle = pal.light ? "#9e4231" : "#d6ad5c";
    eCtx.textAlign = "center";
    eCtx.fillText(kicker, cssW * 0.5, 66);

    const gAnchors = [152, 276, 400, 524, 648];
    eCtx.strokeStyle = pal.cord;
    eCtx.lineWidth = 1.7;
    eCtx.lineCap = "round";
    eCtx.beginPath();
    eCtx.moveTo(gAnchors[0], 86);
    for (let i = 0; i < gAnchors.length - 1; i++) {
      const mx = (gAnchors[i] + gAnchors[i + 1]) * 0.5;
      eCtx.quadraticCurveTo(mx, 100, gAnchors[i + 1], 86);
    }
    eCtx.stroke();

    const gBulbs = [
      { x: 214, y: 93 }, { x: 276, y: 86 }, { x: 338, y: 93 },
      { x: 400, y: 86 }, { x: 462, y: 93 }, { x: 524, y: 86 }, { x: 586, y: 93 }
    ];
    const pCols = pal.light ? LETTERPRESS_INKS : pal.colors;
    gBulbs.forEach((gb, gi) => {
      const col = pCols[gi % pCols.length];
      if (!pal.light) {
        const gGrad = eCtx.createRadialGradient(gb.x, gb.y, 0.3, gb.x, gb.y, 9);
        gGrad.addColorStop(0, col + "88");
        gGrad.addColorStop(1, col + "00");
        eCtx.fillStyle = gGrad;
        eCtx.beginPath();
        eCtx.arc(gb.x, gb.y, 9, 0, Math.PI * 2);
        eCtx.fill();
      }
      eCtx.fillStyle = col;
      eCtx.strokeStyle = pal.light ? "#1b4332" : "rgba(0,0,0,0.45)";
      eCtx.lineWidth = 0.8;
      eCtx.beginPath();
      eCtx.arc(gb.x, gb.y, 3.1, 0, Math.PI * 2);
      eCtx.fill();
      eCtx.stroke();
    });
    eCtx.restore();

    // Hero HUD-free 100% Untangled holiday message strung between brass wall rosettes
    const chars = clean.split("");
    const n = chars.length;
    const sidePad = 94;
    const availW = cssW - sidePad * 2;
    let bulbScale = 0.85;
    let bulbStep = 3;
    const strokes = [];
    const extraDotBulbs = [];
    let firstPt = null;
    let lastPt = null;
    let mainCursivePts = null;

    if (isCursive) {
      let unitSpan = 0;
      chars.forEach((ch) => { unitSpan += (ch === " " ? 0.56 : 1.0); });
      const maxCharH = 126;
      const fitCharW = availW / Math.max(1, unitSpan);
      const charW = Math.min(maxCharH * 0.78, fitCharW);
      const charH = Math.min(maxCharH, charW / 0.68);
      const totalW = unitSpan * charW;
      const startX = sidePad + (availW - totalW) * 0.5;
      const startY = (cssH - charH * 1.06) * 0.5 - 2;
      bulbScale = Math.max(0.68, Math.min(1.05, charW / 46));
      bulbStep = charW < 30 ? 4 : 3;
      const cGeo = buildCursiveCordGeometry(clean, startX, startY, charW, charH, 4.2);
      mainCursivePts = cGeo.mainPts;
      if (mainCursivePts.length > 0) {
        firstPt = mainCursivePts[0];
        lastPt = mainCursivePts[mainCursivePts.length - 1];
        strokes.push({ pts: mainCursivePts, isJumper: false, seed: 1 });
      }
      cGeo.accents.forEach((acc, ai) => {
        if (acc.type === "dot") {
          extraDotBulbs.push({ x: acc.pt.x, y: acc.pt.y, ang: -Math.PI * 0.5, color: "#f0c97a", phase: ai * 1.7, power: 1 });
        } else if (acc.type === "bar") {
          strokes.push({ pts: acc.pts, isJumper: false, seed: 20 + ai });
        }
      });
    } else {
      const gapRatio = n >= 10 ? 0.24 : 0.30;
      const maxCharH = 148;
      const fitCharW = availW / Math.max(1, n + Math.max(0, n - 1) * gapRatio);
      const charW = Math.min(maxCharH * 0.68, fitCharW);
      const charH = Math.min(maxCharH, charW / 0.66);
      const gap = Math.min(charW * gapRatio, 28);
      const totalW = n * charW + Math.max(0, n - 1) * gap;
      const startX = sidePad + (availW - totalW) * 0.5;
      const startY = (cssH - charH) * 0.5 - 2;
      bulbScale = Math.max(0.72, Math.min(1.12, charW / 42));
      bulbStep = charW < 28 ? 4 : 3;

      let seedIdx = 1;
      let prevEnd = null;
      let firstCharIdx = -1;
      let lastCharIdx = -1;
      chars.forEach((ch, ci) => {
        if (ch !== " ") {
          if (firstCharIdx < 0) firstCharIdx = ci;
          lastCharIdx = ci;
        }
      });

      chars.forEach((ch, ci) => {
        const cx = startX + ci * (charW + gap);
        const cy = startY;
        if (ch === " ") {
          prevEnd = null;
          return;
        }
        const glyph = GLYPHS[ch] || GLYPHS["O"];
        glyph.forEach((rawStroke) => {
          const pts = rawStroke.map(([px, py]) => ({ x: cx + px * charW, y: cy + py * charH }));
          const dense = resamplePolyline(pts, 4.5);
          if (ci === firstCharIdx) {
            dense.forEach((pt) => {
              if (!firstPt || pt.x < firstPt.x) firstPt = pt;
            });
          }
          if (ci === lastCharIdx) {
            dense.forEach((pt) => {
              if (!lastPt || pt.x > lastPt.x) lastPt = pt;
            });
          }
          if (prevEnd) {
            const first = dense[0];
            const jumper = [];
            for (let k = 0; k <= 10; k++) {
              const t = k / 10;
              jumper.push({
                x: prevEnd.x + (first.x - prevEnd.x) * t,
                y: prevEnd.y + (first.y - prevEnd.y) * t + Math.sin(t * Math.PI) * 9
              });
            }
            strokes.push({ pts: jumper, isJumper: true, seed: seedIdx++ });
          }
          strokes.push({ pts: dense, isJumper: false, seed: seedIdx++ });
          prevEnd = dense[dense.length - 1];
        });
      });
    }

    const leftRosette = { x: 56, y: cssH * 0.49 };
    const rightRosette = { x: cssW - 56, y: cssH * 0.49 };
    eCtx.save();
    eCtx.strokeStyle = pal.cord;
    eCtx.lineWidth = 2.4;
    eCtx.lineCap = "round";
    if (firstPt) {
      eCtx.beginPath();
      eCtx.moveTo(leftRosette.x, leftRosette.y);
      eCtx.quadraticCurveTo((leftRosette.x + firstPt.x) * 0.5, Math.max(leftRosette.y, firstPt.y) + 24, firstPt.x, firstPt.y);
      eCtx.stroke();
    }
    if (lastPt) {
      eCtx.beginPath();
      eCtx.moveTo(lastPt.x, lastPt.y);
      eCtx.quadraticCurveTo((lastPt.x + rightRosette.x) * 0.5, Math.max(rightRosette.y, lastPt.y) + 24, rightRosette.x, rightRosette.y);
      eCtx.stroke();
    }
    eCtx.restore();
    drawLetterpressRosette(eCtx, leftRosette.x, leftRosette.y, pal.light);
    drawLetterpressRosette(eCtx, rightRosette.x, rightRosette.y, pal.light);

    const bulbs = [];
    strokes.forEach((st) => {
      if (st.isJumper) {
        eCtx.save();
        eCtx.strokeStyle = pal.light ? "rgba(27, 67, 50, 0.28)" : "rgba(70, 128, 88, 0.34)";
        eCtx.lineWidth = 1.25;
        eCtx.setLineDash([3, 3.5]);
        eCtx.beginPath();
        st.pts.forEach((pt, idx) => (idx === 0 ? eCtx.moveTo(pt.x, pt.y) : eCtx.lineTo(pt.x, pt.y)));
        eCtx.stroke();
        eCtx.restore();
        return;
      }

      eCtx.save();
      eCtx.lineCap = "round";
      eCtx.lineJoin = "round";
      if (!pal.light) {
        eCtx.strokeStyle = "rgba(0,0,0,0.45)";
        eCtx.lineWidth = 4.2;
        eCtx.beginPath();
        st.pts.forEach((pt, idx) => (idx === 0 ? eCtx.moveTo(pt.x + 1, pt.y + 1.6) : eCtx.lineTo(pt.x + 1, pt.y + 1.6)));
        eCtx.stroke();
      }
      eCtx.strokeStyle = pal.cord;
      eCtx.lineWidth = 2.8;
      eCtx.beginPath();
      st.pts.forEach((pt, idx) => (idx === 0 ? eCtx.moveTo(pt.x, pt.y) : eCtx.lineTo(pt.x, pt.y)));
      eCtx.stroke();
      eCtx.restore();

      for (let i = 0; i < st.pts.length; i += bulbStep) {
        const p = st.pts[i];
        const prev = st.pts[Math.max(0, i - 1)];
        const next = st.pts[Math.min(st.pts.length - 1, i + 1)];
        bulbs.push({
          x: p.x,
          y: p.y,
          ang: Math.atan2(next.y - prev.y, next.x - prev.x),
          color: pCols[(bulbs.length + st.seed) % pCols.length],
          phase: hash(st.seed * 31 + i) * Math.PI * 2,
          power: 1
        });
      }
    });

    if (mainCursivePts) {
      drawOverCrossings(eCtx, mainCursivePts, pal.bg, pal.cord, pal.light);
    }
    extraDotBulbs.forEach((db) => bulbs.push(db));

    if (pal.light) {
      bulbs.forEach((b, idx) => drawLetterpressBulb(eCtx, b, bulbScale, idx % 2 === 0));
    } else {
      bulbs.forEach((b) => drawBulb(eCtx, b, bulbScale * 1.08));
      bulbs.forEach((b) => drawBulbGlass(eCtx, b, bulbScale));
    }

    // Centered motto + quiet studio colophon
    const motto = holidayMottoFor(clean);
    eCtx.save();
    eCtx.font = "600 11.5px ui-monospace, SFMono-Regular, Menlo, monospace";
    eCtx.fillStyle = pal.light ? "#1b4332" : pal.labelFg;
    eCtx.textAlign = "center";
    eCtx.fillText(motto, cssW * 0.5, cssH - 76);
    const mw = eCtx.measureText(motto).width;
    eCtx.strokeStyle = pal.light ? "#c96844" : "rgba(214, 173, 92, 0.55)";
    eCtx.lineWidth = 1;
    eCtx.beginPath();
    eCtx.moveTo(cssW * 0.5 - mw * 0.5 - 52, cssH - 80);
    eCtx.lineTo(cssW * 0.5 - mw * 0.5 - 14, cssH - 80);
    eCtx.moveTo(cssW * 0.5 + mw * 0.5 + 14, cssH - 80);
    eCtx.lineTo(cssW * 0.5 + mw * 0.5 + 52, cssH - 80);
    eCtx.stroke();

    eCtx.font = "500 10px ui-monospace, SFMono-Regular, Menlo, monospace";
    eCtx.fillStyle = pal.labelMuted;
    eCtx.fillText("HAND-STRUNG IN CHRISTMAS LIGHTS \u00B7 FONT.POCKETGULL.APP", cssW * 0.5, cssH - 46);
    eCtx.restore();

    const a = document.createElement("a");
    const cleanName = clean.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "merry";
    const fromSlug = fromParam.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
    a.download = "christmas-lights-card-" + cleanName + (fromSlug ? "-from-" + fromSlug : "") + "-" + pal.id + ".png";
    a.href = off.toDataURL("image/png");
    a.click();
    flashButton(saveBtn, "Card Saved", "Save PNG");
  }

  function preparePrintCard() {
    if (!printCanvas || !printCtx) return;
    const clean = (wordInput.value || "MERRY").toUpperCase().replace(/[^A-Z0-9!?& ]/g, "").trim() || "MERRY";
    if (printFromValue) {
      printFromValue.textContent = fromParam || "";
    }
    if (printFrontKicker) {
      printFrontKicker.textContent = fromParam
        ? ("WARM WISHES FROM " + fromParam + " \u00B7 WINTER 2026")
        : "SEASON\u2019S GREETINGS \u00B7 WINTER 2026";
    }
    if (printFrontMotto) {
      printFrontMotto.textContent = holidayMottoFor(clean);
    }

    const cssW = 688;
    const cssH = 232;
    const dpr = 4;
    if (printCanvas.width !== cssW * dpr || printCanvas.height !== cssH * dpr) {
      printCanvas.width = cssW * dpr;
      printCanvas.height = cssH * dpr;
    }
    printCtx.setTransform(dpr, 0, 0, dpr, 0, 0);

    // Pure paper-white fill prevents beige box mismatch when browser "Background graphics" is OFF
    printCtx.fillStyle = "#ffffff";
    printCtx.fillRect(0, 0, cssW, cssH);

    const chars = clean.split("");
    const n = chars.length;
    const sidePad = 48;
    const availW = cssW - sidePad * 2;
    let bulbScale = 0.85;
    let bulbStep = 3;
    const strokes = [];
    const printExtraDots = [];
    let firstPt = null;
    let lastPt = null;
    let printCursivePts = null;

    if (isCursive) {
      let unitSpan = 0;
      chars.forEach((ch) => { unitSpan += (ch === " " ? 0.56 : 1.0); });
      const maxCharH = 112;
      const fitCharW = availW / Math.max(1, unitSpan);
      const charW = Math.min(maxCharH * 0.78, fitCharW);
      const charH = Math.min(maxCharH, charW / 0.68);
      const totalW = unitSpan * charW;
      const startX = sidePad + (availW - totalW) * 0.5;
      const startY = (cssH - charH * 1.06) * 0.5 + 4;
      bulbScale = Math.max(0.66, Math.min(1.02, charW / 44));
      bulbStep = charW < 30 ? 4 : 3;
      const cGeo = buildCursiveCordGeometry(clean, startX, startY, charW, charH, 4.2);
      printCursivePts = cGeo.mainPts;
      if (printCursivePts.length > 0) {
        firstPt = printCursivePts[0];
        lastPt = printCursivePts[printCursivePts.length - 1];
        strokes.push({ pts: printCursivePts, isJumper: false, seed: 1 });
      }
      cGeo.accents.forEach((acc, ai) => {
        if (acc.type === "dot") {
          printExtraDots.push({ x: acc.pt.x, y: acc.pt.y, ang: -Math.PI * 0.5, color: "#c48a2c" });
        } else if (acc.type === "bar") {
          strokes.push({ pts: acc.pts, isJumper: false, seed: 20 + ai });
        }
      });
    } else {
      const gapRatio = n >= 10 ? 0.24 : 0.30;
      const maxCharH = 128;
      const fitCharW = availW / Math.max(1, n + Math.max(0, n - 1) * gapRatio);
      const charW = Math.min(maxCharH * 0.68, fitCharW);
      const charH = Math.min(maxCharH, charW / 0.66);
      const gap = Math.min(charW * gapRatio, 26);
      const totalW = n * charW + Math.max(0, n - 1) * gap;
      const startX = sidePad + (availW - totalW) * 0.5;
      const startY = (cssH - charH) * 0.5 + 4;
      bulbScale = Math.max(0.68, Math.min(1.08, charW / 40));
      bulbStep = charW < 28 ? 4 : 3;

      let seedIdx = 1;
      let prevEnd = null;
      let firstCharIdx = -1;
      let lastCharIdx = -1;
      chars.forEach((ch, ci) => {
        if (ch !== " ") {
          if (firstCharIdx < 0) firstCharIdx = ci;
          lastCharIdx = ci;
        }
      });

      chars.forEach((ch, ci) => {
        const cx = startX + ci * (charW + gap);
        const cy = startY;
        if (ch === " ") {
          prevEnd = null;
          return;
        }
        const glyph = GLYPHS[ch] || GLYPHS["O"];
        glyph.forEach((rawStroke) => {
          const pts = rawStroke.map(([px, py]) => ({ x: cx + px * charW, y: cy + py * charH }));
          const dense = resamplePolyline(pts, 4.5);
          if (ci === firstCharIdx) {
            dense.forEach((pt) => {
              if (!firstPt || pt.x < firstPt.x) firstPt = pt;
            });
          }
          if (ci === lastCharIdx) {
            dense.forEach((pt) => {
              if (!lastPt || pt.x > lastPt.x) lastPt = pt;
            });
          }

          if (prevEnd) {
            const first = dense[0];
            const jumper = [];
            for (let k = 0; k <= 10; k++) {
              const t = k / 10;
              jumper.push({
                x: prevEnd.x + (first.x - prevEnd.x) * t,
                y: prevEnd.y + (first.y - prevEnd.y) * t + Math.sin(t * Math.PI) * 9
              });
            }
            strokes.push({ pts: jumper, isJumper: true, seed: seedIdx++ });
          }
          strokes.push({ pts: dense, isJumper: false, seed: seedIdx++ });
          prevEnd = dense[dense.length - 1];
        });
      });
    }

    // Lead-in and lead-out draped spruce garlands anchored to brass wall rosettes
    const leftRosette = { x: 20, y: cssH * 0.48 };
    const rightRosette = { x: cssW - 20, y: cssH * 0.48 };
    printCtx.save();
    printCtx.strokeStyle = "#1b4332";
    printCtx.lineWidth = 2.1;
    printCtx.lineCap = "round";
    if (firstPt) {
      printCtx.beginPath();
      printCtx.moveTo(leftRosette.x, leftRosette.y);
      printCtx.quadraticCurveTo(
        (leftRosette.x + firstPt.x) * 0.5,
        Math.max(leftRosette.y, firstPt.y) + 22,
        firstPt.x,
        firstPt.y
      );
      printCtx.stroke();
    }
    if (lastPt) {
      printCtx.beginPath();
      printCtx.moveTo(lastPt.x, lastPt.y);
      printCtx.quadraticCurveTo(
        (lastPt.x + rightRosette.x) * 0.5,
        Math.max(rightRosette.y, lastPt.y) + 22,
        rightRosette.x,
        rightRosette.y
      );
      printCtx.stroke();
    }
    printCtx.restore();
    drawLetterpressRosette(printCtx, leftRosette.x, leftRosette.y);
    drawLetterpressRosette(printCtx, rightRosette.x, rightRosette.y);

    const bulbs = [];
    strokes.forEach((st) => {
      if (st.isJumper) {
        printCtx.save();
        printCtx.strokeStyle = "rgba(27, 67, 50, 0.28)";
        printCtx.lineWidth = 1.15;
        printCtx.setLineDash([3, 3.5]);
        printCtx.beginPath();
        st.pts.forEach((pt, idx) => (idx === 0 ? printCtx.moveTo(pt.x, pt.y) : printCtx.lineTo(pt.x, pt.y)));
        printCtx.stroke();
        printCtx.restore();
        return;
      }

      printCtx.save();
      printCtx.lineCap = "round";
      printCtx.lineJoin = "round";
      printCtx.strokeStyle = "#1b4332";
      printCtx.lineWidth = 2.7;
      printCtx.beginPath();
      st.pts.forEach((pt, idx) => (idx === 0 ? printCtx.moveTo(pt.x, pt.y) : printCtx.lineTo(pt.x, pt.y)));
      printCtx.stroke();

      printCtx.strokeStyle = "rgba(246, 242, 235, 0.36)";
      printCtx.lineWidth = 0.75;
      printCtx.setLineDash([4, 5]);
      printCtx.stroke();
      printCtx.restore();

      for (let i = 0; i < st.pts.length; i += bulbStep) {
        const p = st.pts[i];
        const prev = st.pts[Math.max(0, i - 1)];
        const next = st.pts[Math.min(st.pts.length - 1, i + 1)];
        bulbs.push({
          x: p.x,
          y: p.y,
          ang: Math.atan2(next.y - prev.y, next.x - prev.x),
          color: LETTERPRESS_INKS[(bulbs.length + st.seed) % LETTERPRESS_INKS.length]
        });
      }
    });

    if (printCursivePts) {
      drawOverCrossings(printCtx, printCursivePts, "#ffffff", "#1b4332", true);
    }
    printExtraDots.forEach((db) => bulbs.push(db));

    bulbs.forEach((b, idx) => {
      drawLetterpressBulb(printCtx, b, bulbScale, idx % 2 === 0);
    });
  }

  function runPrintCard() {
    preparePrintCard();
    window.print();
  }

  window.addEventListener("beforeprint", preparePrintCard);

  if (giftPrintBtn) {
    giftPrintBtn.addEventListener("click", runPrintCard);
  }

  if (openGiftBoxBtn) {
    openGiftBoxBtn.addEventListener("click", () => {
      playBoxOpen();
      giftAct = 2;
      mode = "tangled";
      untanglePct = 6;
      looseBulbs.clear();
      kintsugiShunts.clear();
      rebuildBrokenChars();
      syncControls();
      syncGiftUi();
      renderMain();
      const midKey = pickMiddleBulbKey();
      if (midKey) {
        looseBulbs.add(midKey);
        rebuildBrokenChars();
        renderMain();
      }
    });
  }

  if (giftPrimaryBtn) {
    giftPrimaryBtn.addEventListener("click", () => {
      if (giftAct === 2) {
        playVintageClick(true);
        startPullAnimation(100);
      } else if (giftAct === 2.5) {
        completeGiftShunt();
      } else if (giftAct === 3) {
        giftAct = 1;
        hearthMode = false;
        syncHearthButtons();
        looseBulbs.clear();
        kintsugiShunts.clear();
        rebuildBrokenChars();
        syncGiftUi();
      }
    });
  }

  if (crimpShuntBtn) {
    crimpShuntBtn.addEventListener("click", completeGiftShunt);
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

  function hitTestPlug(mx, my) {
    if (!plugHitBox) return false;
    return mx >= plugHitBox.x && mx <= plugHitBox.x + plugHitBox.w
      && my >= plugHitBox.y && my <= plugHitBox.y + plugHitBox.h;
  }

  canvas.addEventListener("pointerdown", (evt) => {
    const rect = canvas.getBoundingClientRect();
    const mx = evt.clientX - rect.left;
    const my = evt.clientY - rect.top;
    if (hitTestPlug(mx, my)) return;
    dragActive = true;
    didDrag = false;
    dragStartX = evt.clientX;
    dragStartPct = untanglePct;
    lastRatchet = Math.floor(untanglePct / 18);
  });

  window.addEventListener("pointermove", (evt) => {
    if (!dragActive) return;
    const dx = evt.clientX - dragStartX;
    if (!didDrag && Math.abs(dx) <= 8) return;
    didDrag = true;
    canvas.classList.add("is-dragging");
    springAnim = null;
    if (mode === "untangled") mode = "tangled";
    const span = Math.max(240, canvas.clientWidth * 0.46);
    untanglePct = Math.max(0, Math.min(100, dragStartPct + (dx / span) * 100));
    const ratchet = Math.floor(untanglePct / 18);
    if (ratchet !== lastRatchet) {
      lastRatchet = ratchet;
      playVintageClick(dx > 0);
    }
    syncControls();
    renderMain();
  });

  function endDrag() {
    if (!dragActive) return;
    dragActive = false;
    canvas.classList.remove("is-dragging");
    if (didDrag) {
      suppressClickUntil = performance.now() + 250;
      if (untanglePct >= 78 && untanglePct < 100) {
        startPullAnimation(100);
      } else if (untanglePct >= 98) {
        advanceGiftActAfterUntangle();
      }
    }
  }

  window.addEventListener("pointerup", endDrag);
  window.addEventListener("pointercancel", endDrag);

  canvas.addEventListener("click", (evt) => {
    if (performance.now() < suppressClickUntil) return;
    const rect = canvas.getBoundingClientRect();
    const mx = evt.clientX - rect.left;
    const my = evt.clientY - rect.top;
    if (hitTestPlug(mx, my)) {
      pluggedIn = !pluggedIn;
      playBakeliteThunk(pluggedIn);
      if (reducedMotion) {
        powerLevel = pluggedIn ? 1 : 0;
      } else {
        requestAnimationFrame(tick);
      }
      renderMain();
      return;
    }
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
    if (isGiftMode && giftAct === 2.5 && brokenChars.has(best.charKey)) {
      completeGiftShunt();
      return;
    }
    if (brokenChars.has(best.charKey)) {
      const prefix = best.charKey + ":";
      Array.from(looseBulbs).forEach((k) => {
        if (k.startsWith(prefix)) {
          looseBulbs.delete(k);
          kintsugiShunts.add(k);
        }
      });
      rebuildBrokenChars();
      playBrassChime();
      renderMain();
      return;
    }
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

  if (styleBtn) {
    styleBtn.addEventListener("click", () => {
      isCursive = !isCursive;
      looseBulbs.clear();
      kintsugiShunts.clear();
      rebuildBrokenChars();
      playVintageClick(isCursive);
      if (isCursive && fontTestInput) {
        fontTestInput.value = wordInput.value || "gingerbread";
        syncCursiveTesterText();
        setFontPreviewMode("cursive");
      }
      syncUrl();
      syncControls();
      renderAll();
      if (document.body.classList.contains("is-print-preview")) {
        preparePrintCard();
      }
    });
  }

  paletteBtn.addEventListener("click", () => {
    paletteIdx = (paletteIdx + 1) % PALETTES.length;
    syncUrl();
    syncControls();
    renderAll();
  });

  wordInput.addEventListener("input", () => {
    const val = wordInput.value || "";
    if (val.length > prevWordLen) {
      playLetterChime(val[val.length - 1]);
    }
    prevWordLen = val.length;
    syncUrl();
    renderMain();
    if (document.body.classList.contains("is-print-preview")) {
      preparePrintCard();
    }
  });

  if (fromInput) {
    fromInput.addEventListener("input", () => {
      fromParam = (fromInput.value || "").toUpperCase().replace(/[^A-Z0-9 .&-]/g, "").slice(0, 20);
      if (fromInput.value !== fromParam) {
        fromInput.value = fromParam;
      }
      syncUrl();
      if (isGiftMode) syncGiftUi();
      if (document.body.classList.contains("is-print-preview")) {
        preparePrintCard();
      }
    });
  }

  if (copyCardBtn) {
    copyCardBtn.addEventListener("click", () => {
      const cardUrl = new URL(window.location.href);
      const cleanWord = (wordInput.value || "MERRY").trim().toUpperCase();
      cardUrl.searchParams.delete("card");
      cardUrl.searchParams.delete("printpreview");
      cardUrl.searchParams.set("gift", "1");
      cardUrl.searchParams.set("word", cleanWord);
      if (fromParam) {
        cardUrl.searchParams.set("from", fromParam);
      } else {
        cardUrl.searchParams.delete("from");
      }
      if (isCursive) {
        cardUrl.searchParams.set("style", "cursive");
      } else {
        cardUrl.searchParams.delete("style");
      }
      if (paletteIdx > 0) {
        cardUrl.searchParams.set("palette", PALETTES[paletteIdx].id);
      } else {
        cardUrl.searchParams.delete("palette");
      }
      const out = cardUrl.toString();
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(out).then(() => {
          flashButton(copyCardBtn, "Gift Copied", "Gift Link");
        }).catch(() => {
          flashButton(copyCardBtn, "Copy Failed", "Gift Link");
        });
      } else {
        window.prompt("Copy your 3-act gift box link:", out);
      }
    });
  }

  if (printCardBtn) {
    printCardBtn.addEventListener("click", runPrintCard);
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

  saveBtn.addEventListener("click", exportKeepsakePng);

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
    prevWordLen = wordInput.value.length;
    playLetterChime(hit.ch);
    syncUrl();
    renderMain();
  });

  window.addEventListener("resize", renderAll);

  if (params.get("printpreview") === "1") {
    document.body.classList.add("is-print-preview");
  }
  if (isCursive && fontTestInput) {
    fontTestInput.value = wordInput.value || "gingerbread";
    syncCursiveTesterText();
    setFontPreviewMode("cursive");
  }

  syncControls();
  syncHearthButtons();
  renderAll();
  preparePrintCard();
  if (!reducedMotion) {
    requestAnimationFrame(tick);
  }
})();
