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

  const BULB_PALETTE = ["#ffb347", "#ff4d5a", "#3fb950", "#4da6ff", "#fff1cf"];
  const reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const canvas = document.getElementById("lightsCanvas");
  const ctx = canvas.getContext("2d");
  const modeBtns = {
    split: document.getElementById("modeSplit"),
    tangled: document.getElementById("modeTangled"),
    untangled: document.getElementById("modeUntangled")
  };
  const slider = document.getElementById("untangleSlider");
  const readout = document.getElementById("untangleReadout");
  const wordInput = document.getElementById("wordInput");
  const statusNote = document.getElementById("statusNote");
  const saveBtn = document.getElementById("savePngBtn");

  const params = new URLSearchParams(window.location.search);
  const urlWord = params.get("word");
  if (urlWord) {
    wordInput.value = urlWord.toUpperCase().replace(/[^A-Z0-9!?& ]/g, "").slice(0, 12) || "MERRY";
  }

  let mode = "split";
  let untanglePct = 12;
  let animTime = 0;

  function hash(n) {
    const s = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
    return s - Math.floor(s);
  }

  function syncModeButtons() {
    Object.keys(modeBtns).forEach((k) => {
      modeBtns[k].classList.toggle("active", k === mode);
    });
    const tangleShown = 100 - untanglePct;
    if (mode === "split") {
      statusNote.textContent = "01 · TANGLED (" + tangleShown + "% knot) vs. 02 · UNTANGLED (100%)";
    } else if (mode === "tangled") {
      statusNote.textContent = "Drag right to Untangle · " + untanglePct + "% untangled";
    } else {
      statusNote.textContent = "02 · UNTANGLED (100%) - precision monoline bulb paths";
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

  function drawCordAndBulbs(word, boxX, boxY, boxW, boxH, tangleAmt) {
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
          strokesWorld.push({ pts: jumper, isJumper: true, seed: seedIdx++ });
        }

        strokesWorld.push({ pts: dense, isJumper: false, seed: seedIdx++ });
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
      ctx.strokeStyle = "rgba(0,0,0,0.58)";
      ctx.lineWidth = 4.4;
      ctx.beginPath();
      warped.forEach((pt, idx) => (idx === 0 ? ctx.moveTo(pt.x + 1, pt.y + 1.8) : ctx.lineTo(pt.x + 1, pt.y + 1.8)));
      ctx.stroke();

      ctx.strokeStyle = "#225a35";
      ctx.lineWidth = 2.8;
      ctx.stroke();

      ctx.strokeStyle = "rgba(112, 188, 130, 0.42)";
      ctx.lineWidth = 0.9;
      ctx.setLineDash([4, 5]);
      ctx.stroke();
      ctx.restore();

      for (let i = 0; i < warped.length; i += 3) {
        const p = warped[i];
        const prev = warped[Math.max(0, i - 1)];
        const next = warped[Math.min(warped.length - 1, i + 1)];
        const ang = Math.atan2(next.y - prev.y, next.x - prev.x);
        bulbs.push({
          x: p.x,
          y: p.y,
          ang: ang + (tangleAmt > 0.01 ? (hash(st.seed * 19 + i) - 0.5) * 1.9 * tangleAmt : 0),
          color: BULB_PALETTE[(bulbs.length + st.seed) % BULB_PALETTE.length],
          phase: hash(st.seed * 31 + i) * Math.PI * 2
        });
      }
    });

    bulbs.forEach((b) => {
      const shimmer = reducedMotion ? 1 : 0.86 + 0.14 * Math.sin(animTime * 1.8 + b.phase);
      const r = 15 * shimmer;
      const grad = ctx.createRadialGradient(b.x, b.y, 0.5, b.x, b.y, r);
      grad.addColorStop(0, b.color + "cc");
      grad.addColorStop(0.45, b.color + "44");
      grad.addColorStop(1, b.color + "00");
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(b.x, b.y, r, 0, Math.PI * 2);
      ctx.fill();
    });

    bulbs.forEach((b) => {
      ctx.save();
      ctx.translate(b.x, b.y);
      ctx.rotate(b.ang + Math.PI * 0.5);
      ctx.fillStyle = "#9c7c48";
      ctx.fillRect(-2, -1.3, 4, 2.6);
      ctx.fillStyle = b.color;
      ctx.beginPath();
      ctx.ellipse(0, -4.8, 2.7, 3.9, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#fffdf5";
      ctx.beginPath();
      ctx.ellipse(0, -4.5, 1, 1.5, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    });
  }

  function drawBandLabel(label, sublabel, x, y, w) {
    ctx.save();
    ctx.font = "600 12px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = "#eae3d2";
    ctx.fillText(label, x + 14, y + 22);
    ctx.font = "400 12px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = "#9c9384";
    const tw = ctx.measureText(sublabel).width;
    if (w > 280) {
      ctx.fillText(sublabel, x + w - tw - 14, y + 22);
    }
    ctx.restore();
  }

  function render() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const cssW = canvas.clientWidth || 900;
    const cssH = canvas.clientHeight || 460;
    if (canvas.width !== Math.round(cssW * dpr) || canvas.height !== Math.round(cssH * dpr)) {
      canvas.width = Math.round(cssW * dpr);
      canvas.height = Math.round(cssH * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    ctx.fillStyle = "#111315";
    ctx.fillRect(0, 0, cssW, cssH);

    const word = wordInput.value || "MERRY";
    const tangleAmt = (100 - untanglePct) / 100;
    const tangleShown = 100 - untanglePct;

    if (mode === "split") {
      const halfH = Math.floor(cssH / 2);
      drawBandLabel("01 · TANGLED", "ATTIC KNOT (" + tangleShown + "%)", 0, 0, cssW);
      drawCordAndBulbs(word, 0, 0, cssW, halfH, tangleAmt);

      ctx.strokeStyle = "#3a352d";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(0, halfH + 0.5);
      ctx.lineTo(cssW, halfH + 0.5);
      ctx.stroke();

      drawBandLabel("02 · UNTANGLED", "MONOLINE GLYPHS (100%)", 0, halfH, cssW);
      drawCordAndBulbs(word, 0, halfH, cssW, cssH - halfH, 0);
    } else if (mode === "tangled") {
      drawBandLabel("01 · MORPH", untanglePct + "% UNTANGLED", 0, 0, cssW);
      drawCordAndBulbs(word, 0, 0, cssW, cssH, tangleAmt);
    } else {
      drawBandLabel("02 · UNTANGLED", "CLEAN ROUTING", 0, 0, cssW);
      drawCordAndBulbs(word, 0, 0, cssW, cssH, 0);
    }
  }

  function tick(ts) {
    animTime = ts * 0.001;
    render();
    if (!reducedMotion) {
      requestAnimationFrame(tick);
    }
  }

  modeBtns.split.addEventListener("click", () => { mode = "split"; syncModeButtons(); render(); });
  modeBtns.tangled.addEventListener("click", () => { mode = "tangled"; syncModeButtons(); render(); });
  modeBtns.untangled.addEventListener("click", () => { mode = "untangled"; syncModeButtons(); render(); });

  slider.addEventListener("input", () => {
    untanglePct = Number(slider.value);
    readout.textContent = untanglePct + "%";
    if (mode === "untangled") mode = "tangled";
    syncModeButtons();
    render();
  });

  wordInput.addEventListener("input", () => { render(); });

  saveBtn.addEventListener("click", () => {
    render();
    const a = document.createElement("a");
    const cleanName = (wordInput.value || "merry").toLowerCase().replace(/[^a-z0-9]/g, "") || "merry";
    a.download = "christmas-lights-font-" + cleanName + "-" + mode + ".png";
    a.href = canvas.toDataURL("image/png");
    a.click();
  });

  window.addEventListener("resize", render);

  syncModeButtons();
  if (reducedMotion) {
    render();
  } else {
    requestAnimationFrame(tick);
  }
})();
