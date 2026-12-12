/**
 * PocketGull Artisan Foundry Controller (artisan_foundry.html)
 * External module for CSP Observatory 125+ zero-unsafe-inline compliance.
 */
(function () {
  'use strict';

  document.addEventListener('DOMContentLoaded', function () {
    var stage = document.getElementById('kintsugiTester');
    var card = stage ? stage.closest('.specimen-kintsugi') : null;
    var btns = document.querySelectorAll('.specimen-kintsugi .pal-btn');

    btns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        btns.forEach(function (b) {
          b.classList.remove('active');
          b.setAttribute('aria-pressed', 'false');
        });
        btn.classList.add('active');
        btn.setAttribute('aria-pressed', 'true');

        var pal = btn.getAttribute('data-palette');
        var bg = btn.getAttribute('data-bg');
        if (stage && pal) {
          stage.style.fontPalette = pal;
        }
        if (card && bg) {
          card.style.background = bg;
          var isLight = bg !== '#0f172a';
          card.style.color = isLight ? '#1c1917' : '#f8fafc';
          var desc = card.querySelector('.kintsugi-desc');
          if (desc) {
            desc.style.color = isLight ? '#44403c' : '#cbd5e1';
          }
          var palTitle = card.querySelector('.kintsugi-pal-title');
          if (palTitle) {
            palTitle.style.color = isLight ? '#78350f' : '#fde68a';
          }
        }
      });
    });

    // PocketGull Secession CPAL Palette Switcher
    var secStage = document.getElementById('secessionTester');
    var secCard = secStage ? secStage.closest('.specimen-secession') : null;
    var secBtns = document.querySelectorAll('.sec-pal-btn');
    secBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        secBtns.forEach(function (b) {
          b.classList.remove('active');
          b.setAttribute('aria-pressed', 'false');
        });
        btn.classList.add('active');
        btn.setAttribute('aria-pressed', 'true');
        var pal = btn.getAttribute('data-palette');
        var bg = btn.getAttribute('data-bg');
        if (secStage && pal) {
          secStage.style.fontPalette = pal;
        }
        if (secCard && bg) {
          secCard.style.background = bg;
        }
      });
    });

    // PocketGull Kumiko CPAL Palette Switcher (syncs both v1 & v2 side-by-side testers)
    var kumStages = document.querySelectorAll('.kumiko-stage');
    var kumCard = document.querySelector('.specimen-kumiko');
    var kumBtns = document.querySelectorAll('.kum-pal-btn');
    kumBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        kumBtns.forEach(function (b) {
          b.classList.remove('active');
          b.setAttribute('aria-pressed', 'false');
        });
        btn.classList.add('active');
        btn.setAttribute('aria-pressed', 'true');
        var pal = btn.getAttribute('data-palette');
        var bg = btn.getAttribute('data-bg');
        if (pal) {
          kumStages.forEach(function (st) {
            st.style.fontPalette = pal;
          });
        }
        if (kumCard && bg) {
          kumCard.style.background = bg;
          var isDark = bg === '#1c1917' || bg === '#12271e';
          kumCard.style.color = isDark ? '#f8fafc' : '#1c1917';
          var desc = kumCard.querySelector('.kumiko-desc');
          if (desc) {
            desc.style.color = isDark ? '#cbd5e1' : '#44403c';
          }
          var palTitle = kumCard.querySelector('.kumiko-pal-title');
          if (palTitle) {
            palTitle.style.color = isDark ? '#fde68a' : '#78350f';
          }
          kumCard.querySelectorAll('.kumiko-sub').forEach(function (sub) {
            sub.style.color = isDark ? '#fde68a' : '#78350f';
          });
        }
      });
    });

    // PocketGull Astrolabe 3-Color CPAL Palette Switcher (syncs Normal + Animated stages)
    var astStage = document.getElementById('astrolabeTester');
    var astAnimStage = document.getElementById('astrolabeAnimated');
    var astStages = document.querySelectorAll('.astrolabe-stage');
    var astCard = document.querySelector('.specimen-astrolabe');
    var astBtns = document.querySelectorAll('.ast-pal-btn');
    astBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        astBtns.forEach(function (b) {
          b.classList.remove('active');
          b.setAttribute('aria-pressed', 'false');
        });
        btn.classList.add('active');
        btn.setAttribute('aria-pressed', 'true');
        var pal = btn.getAttribute('data-palette');
        var bg = btn.getAttribute('data-bg');
        if (pal) {
          astStages.forEach(function (st) {
            st.style.fontPalette = pal;
          });
        }
        if (astCard && bg) {
          astCard.style.background = bg;
          var isLight = bg === '#f5efe2';
          astCard.style.color = isLight ? '#1c1917' : '#f8fafc';
          var desc = astCard.querySelector('.astrolabe-desc');
          if (desc) {
            desc.style.color = isLight ? '#44403c' : '#cbd5e1';
          }
          var palTitle = astCard.querySelector('.astrolabe-pal-title');
          if (palTitle) {
            palTitle.style.color = isLight ? '#78350f' : '#fde68a';
          }
          var eyebrow = astCard.querySelector('.astrolabe-eyebrow');
          if (eyebrow) {
            eyebrow.style.color = isLight ? '#8c4b24' : '#fbbf24';
          }
          astCard.querySelectorAll('.astrolabe-sub').forEach(function (sub) {
            sub.style.color = isLight ? '#8c4b24' : '#fde68a';
          });
        }
      });
    });

    // Dedicated Animated Astrolabe Example (honors prefers-reduced-motion)
    var astAutoBtn = document.getElementById('astrolabeAutoBtn');
    var astAutoReadout = document.getElementById('astrolabeAutoReadout');
    if (astAnimStage && astAutoBtn) {
      var astAutoRaf = null;
      var prefersReduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

      function stopAstAuto() {
        if (astAutoRaf) {
          cancelAnimationFrame(astAutoRaf);
          astAutoRaf = null;
        }
        astAutoBtn.classList.remove('active');
        astAutoBtn.setAttribute('aria-pressed', 'false');
        astAutoBtn.textContent = '▶ Play Orbit (0.1 Hz)';
      }

      function startAstAuto() {
        if (astAutoRaf) { return; }
        astAutoBtn.classList.add('active');
        astAutoBtn.setAttribute('aria-pressed', 'true');
        astAutoBtn.textContent = '■ Pause Orbit (0.1 Hz)';
        var t0 = performance.now();
        function tick(now) {
          var elapsed = (now - t0) / 1000.0;
          var phase = elapsed * 2.0 * Math.PI * 0.1;
          var puls = 50 + 36 * Math.sin(phase);
          var pivt = 38 * Math.sin(phase * 0.5);
          astAnimStage.style.fontVariationSettings = '"PULS" ' + puls.toFixed(1) + ', "PIVT" ' + pivt.toFixed(1);
          if (astAutoReadout) {
            astAutoReadout.textContent = 'PULS ' + Math.round(puls) + ' · PIVT ' + Math.round(pivt) + '°';
          }
          astAutoRaf = requestAnimationFrame(tick);
        }
        astAutoRaf = requestAnimationFrame(tick);
      }

      astAutoBtn.addEventListener('click', function () {
        if (astAutoRaf) { stopAstAuto(); } else { startAstAuto(); }
      });

      if (prefersReduced) {
        stopAstAuto();
      } else {
        startAstAuto();
      }
    }

    // Interactive Sentence Composer (Plain English -> Framed Kinetic Typesetting + Musical Experiments)
    var compInput = document.getElementById('composerInput');
    var compFont = document.getElementById('composerFont');
    var compSoundMode = document.getElementById('composerSoundMode');
    var compMeter = document.getElementById('composerMeter');
    var compOut = document.getElementById('composerOutput');
    var compBall = document.getElementById('composerBall');
    var compBallCyan = document.getElementById('composerBallCyan');
    var compCopy = document.getElementById('composerCopyBtn');
    var compStepBtn = document.getElementById('composerStepBtn');
    var compSyllables = document.getElementById('composerSyllables');
    var chkFrame = document.getElementById('chkFrame');
    var chkAnim = document.getElementById('chkAnim');
    var chkDropCaps = document.getElementById('chkDropCaps');
    var chkQuotes = document.getElementById('chkQuotes');

    if (compInput && compFont && compOut && chkFrame && chkAnim && chkDropCaps && chkQuotes) {
      var compRaf = null;
      var ballRaf = null;
      var compAudioCtx = null;
      var compMasterBus = null;
      var compMasterGain = null;
      var pinkNoiseBuf = null;
      var droneNodes = null;
      var lastInteractionAt = performance.now();
      var activeTiles = [];
      var wordTiles = [];
      var frameTiles = [];
      var activePlainText = '';
      var compReduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      if (compReduced) {
        chkAnim.checked = false;
      }

      var fontMeta = {
        astrolabe: {
          family: "'PocketGull Astrolabe VF', monospace",
          palette: '--astrolabe-lapis',
          lineHeight: '1',
          topSeq: '4$1!2@3#5%6^4$1!2@3#5%6^',
          sides: [['3#', '#3'], ['4$', '$4'], ['2@', '@2'], ['1!', '!1']],
          maxPivt: 38,
          scale: [293.66, 329.63, 369.99, 440.00, 493.88, 587.33, 659.25, 739.99],
          droneHz: [146.83, 220.00], // D3 + A3 brass fifth
          timbre: 'celesta'
        },
        kumiko: {
          family: "'PocketGull Kumiko VF', monospace",
          palette: '--kumiko-vf-shousugiban',
          lineHeight: '1',
          topSeq: '7~8+1!2@5%6^7~8+1!2@5%6^',
          sides: [['7~', '~7'], ['8+', '+8'], ['1!', '!1'], ['2@', '@2']],
          maxPivt: 38,
          scale: [293.66, 311.13, 392.00, 440.00, 523.25, 587.33, 622.25, 783.99],
          droneHz: [146.83, 220.00], // Kyoto D + A fifth
          timbre: 'marimba'
        },
        secession: {
          family: "'PocketGull Secession VF', Georgia, serif",
          palette: '--secession-vf-obsidian',
          lineHeight: '1.28',
          topSeq: '',
          sides: [],
          maxPivt: 12,
          scale: [261.63, 293.66, 329.63, 392.00, 440.00, 523.25, 587.33, 659.25],
          droneHz: [130.81, 196.00], // C3 + G3 chamber fifth
          timbre: 'harp'
        }
      };

      function touchActivity() {
        lastInteractionAt = performance.now();
        if (compMasterGain && compAudioCtx) {
          compMasterGain.gain.setTargetAtTime(1.0, compAudioCtx.currentTime, 0.08);
        }
      }

      function ensureComposerAudio() {
        if (!compAudioCtx) {
          var Ctor = window.AudioContext || window.webkitAudioContext;
          if (Ctor) {
            compAudioCtx = new Ctor();
            // Warm Master Low-Pass Ceiling (1,600 Hz felt/wood warmth — prevents ear fatigue)
            compMasterBus = compAudioCtx.createBiquadFilter();
            compMasterBus.type = 'lowpass';
            compMasterBus.frequency.setValueAtTime(1600, compAudioCtx.currentTime);
            compMasterBus.Q.setValueAtTime(0.6, compAudioCtx.currentTime);
            compMasterGain = compAudioCtx.createGain();
            compMasterGain.gain.setValueAtTime(1.0, compAudioCtx.currentTime);
            compMasterBus.connect(compMasterGain);
            compMasterGain.connect(compAudioCtx.destination);
            // Synthesize 1.2s organic pink/brown noise buffer for cardstock, cedar & brass stroke tracing
            var len = Math.floor(compAudioCtx.sampleRate * 1.2);
            pinkNoiseBuf = compAudioCtx.createBuffer(1, len, compAudioCtx.sampleRate);
            var ch0 = pinkNoiseBuf.getChannelData(0);
            var b0 = 0, b1 = 0, b2 = 0;
            for (var n = 0; n < len; n++) {
              var white = Math.random() * 2 - 1;
              b0 = 0.997 * b0 + white * 0.029;
              b1 = 0.985 * b1 + white * 0.032;
              b2 = 0.950 * b2 + white * 0.048;
              ch0[n] = (b0 + b1 + b2 + white * 0.018) * 1.4;
            }
          }
        }
        if (compAudioCtx && compAudioCtx.state === 'suspended') {
          compAudioCtx.resume();
        }
        return compAudioCtx;
      }

      function playTone(freq, mode, opts) {
        var ctx = ensureComposerAudio();
        if (!ctx || !compMasterBus) { return; }
        var cfg = fontMeta[mode] || fontMeta.astrolabe;
        var now = ctx.currentTime + ((opts && opts.delay) || 0);
        // Subtle velocity humanization (±18%) so consecutive loops never feel robotic
        var humanize = 0.82 + Math.random() * 0.34;
        var gainPeak = ((opts && opts.gain) || 0.10) * humanize;
        var dur = (opts && opts.dur) || 0.50;
        var isPerc = !!(opts && opts.perc);

        var master = ctx.createGain();
        master.connect(compMasterBus);

        if (cfg.timbre === 'celesta') {
          var o1 = ctx.createOscillator();
          var o2 = ctx.createOscillator();
          var g2 = ctx.createGain();
          o1.type = 'sine';
          o2.type = 'sine';
          o1.frequency.setValueAtTime(freq, now);
          o2.frequency.setValueAtTime(freq * 2.756, now);
          g2.gain.setValueAtTime(isPerc ? 0.16 : 0.08, now);
          g2.gain.exponentialRampToValueAtTime(0.0008, now + Math.min(0.35, dur));
          o1.connect(master); o2.connect(g2); g2.connect(master);
          master.gain.setValueAtTime(0.001, now);
          master.gain.linearRampToValueAtTime(gainPeak, now + 0.01);
          master.gain.exponentialRampToValueAtTime(0.0008, now + dur);
          o1.start(now); o2.start(now);
          o1.stop(now + dur + 0.05); o2.stop(now + Math.min(0.4, dur + 0.05));
        } else if (cfg.timbre === 'marimba') {
          var m1 = ctx.createOscillator();
          var m2 = ctx.createOscillator();
          var mg2 = ctx.createGain();
          m1.type = 'triangle';
          m2.type = 'sine';
          m1.frequency.setValueAtTime(freq, now);
          m2.frequency.setValueAtTime(freq * 4.0, now);
          mg2.gain.setValueAtTime(isPerc ? 0.20 : 0.10, now);
          mg2.gain.exponentialRampToValueAtTime(0.0008, now + 0.06);
          m1.connect(master); m2.connect(mg2); mg2.connect(master);
          master.gain.setValueAtTime(0.001, now);
          master.gain.linearRampToValueAtTime(gainPeak, now + 0.006);
          master.gain.exponentialRampToValueAtTime(0.0008, now + (isPerc ? 0.22 : dur));
          m1.start(now); m2.start(now);
          m1.stop(now + dur + 0.05); m2.stop(now + 0.08);
        } else {
          var h1 = ctx.createOscillator();
          var filt = ctx.createBiquadFilter();
          h1.type = 'triangle';
          h1.frequency.setValueAtTime(freq, now);
          filt.type = 'lowpass';
          filt.frequency.setValueAtTime(freq * 3.5, now);
          filt.frequency.exponentialRampToValueAtTime(freq * 1.1, now + dur);
          h1.connect(filt); filt.connect(master);
          master.gain.setValueAtTime(0.001, now);
          master.gain.linearRampToValueAtTime(gainPeak, now + 0.012);
          master.gain.exponentialRampToValueAtTime(0.0008, now + dur);
          h1.start(now); h1.stop(now + dur + 0.05);
        }
      }

      function playStrokeTrace(ch, mode) {
        var ctx = ensureComposerAudio();
        if (!ctx || !compMasterBus || !pinkNoiseBuf) { return; }
        var now = ctx.currentTime;
        var isUpper = ch >= 'A' && ch <= 'Z';
        var isCurved = /[OoCcSsGgQqUuBbDdPpRr078~@"'“”‘’?]/.test(ch);
        var isSpace = ch === ' ' || ch === 'Backspace';
        var dur = isSpace ? 0.07 : (isUpper ? 0.165 : (isCurved ? 0.145 : 0.115));

        var src = ctx.createBufferSource();
        src.buffer = pinkNoiseBuf;
        // Start at a random offset in the noise buffer so no two strokes ever sound identical
        var offset = Math.random() * 0.85;

        var bp = ctx.createBiquadFilter();
        bp.type = 'bandpass';
        var fStart = mode === 'kumiko' ? 480 : (mode === 'astrolabe' ? 920 : 620);
        var fPeak = isCurved ? fStart * 1.55 : fStart * 1.22;
        var fEnd = fStart * 0.85;
        bp.Q.setValueAtTime(mode === 'astrolabe' ? 2.8 : (mode === 'kumiko' ? 1.7 : 1.35), now);
        bp.frequency.setValueAtTime(fStart, now);
        bp.frequency.exponentialRampToValueAtTime(fPeak, now + dur * 0.45);
        bp.frequency.exponentialRampToValueAtTime(fEnd, now + dur);

        var env = ctx.createGain();
        var peakGain = (isSpace ? 0.05 : (isUpper ? 0.17 : 0.12)) * (0.85 + Math.random() * 0.3);
        env.gain.setValueAtTime(0.0008, now);
        env.gain.linearRampToValueAtTime(peakGain, now + dur * 0.22);
        env.gain.exponentialRampToValueAtTime(0.0008, now + dur);

        src.connect(bp);
        bp.connect(env);
        env.connect(compMasterBus);
        src.start(now, offset, dur + 0.03);
      }

      function playTileVoice(ch, mode, weight) {
        if (compSoundMode && compSoundMode.value === 'trace') {
          playStrokeTrace(ch, mode);
          return;
        }
        var cfg = fontMeta[mode] || fontMeta.astrolabe;
        var w = typeof weight === 'number' ? weight : 0.85;
        if (ch === ' ') {
          playTone(cfg.scale[0] * 0.5, mode, { gain: 0.05 * w, dur: 0.35 });
          return;
        }
        if (ch === 'Backspace') {
          playTone(cfg.scale[2] * 0.5, mode, { gain: 0.05, dur: 0.14, perc: true });
          return;
        }
        if (ch === '?') {
          playTone(cfg.scale[3], mode, { gain: 0.10 * w, dur: 0.30 });
          playTone(cfg.scale[5], mode, { gain: 0.11 * w, dur: 0.55, delay: 0.09 });
          return;
        }
        if (ch === ',') {
          playTone(cfg.scale[2], mode, { gain: 0.09 * w, dur: 0.35 });
          return;
        }
        var code = ch.charCodeAt(0);
        var isUpper = ch >= 'A' && ch <= 'Z';
        var isLower = ch >= 'a' && ch <= 'z';
        var isQuote = ch === '"' || ch === "'" || ch === '“' || ch === '”' || ch === '‘' || ch === '’';
        var baseFreq = cfg.scale[code % cfg.scale.length];
        if (isUpper || w >= 0.98) {
          // Downbeat or Shift-Cap medallion: deep resonant root + gentle fifth
          playTone(baseFreq * 0.5, mode, { gain: 0.14 * w, dur: 0.78 });
          playTone(baseFreq * 0.75, mode, { gain: 0.06 * w, dur: 0.52, delay: 0.02 });
        } else if (isQuote) {
          playTone(baseFreq * 1.5, mode, { gain: 0.09 * w, dur: 0.55 });
        } else if (isLower) {
          playTone(baseFreq, mode, { gain: 0.10 * w, dur: 0.45 });
        } else {
          playTone(baseFreq * 1.25, mode, { gain: 0.08 * w, dur: 0.25, perc: true });
        }
      }

      function stopDrone() {
        if (!droneNodes) { return; }
        try {
          var now = droneNodes.ctx.currentTime;
          droneNodes.gain.gain.cancelScheduledValues(now);
          droneNodes.gain.gain.linearRampToValueAtTime(0.0001, now + 0.25);
          var refs = droneNodes;
          setTimeout(function () {
            try { refs.o1.stop(); refs.o2.stop(); } catch (_) {}
          }, 300);
        } catch (_) {}
        droneNodes = null;
      }

      function startDrone() {
        stopDrone();
        var ctx = ensureComposerAudio();
        if (!ctx) { return; }
        var cfg = fontMeta[compFont.value] || fontMeta.astrolabe;
        var o1 = ctx.createOscillator();
        var o2 = ctx.createOscillator();
        var filt = ctx.createBiquadFilter();
        var gain = ctx.createGain();
        o1.type = 'sine';
        o2.type = 'triangle';
        o1.frequency.setValueAtTime(cfg.droneHz[0], ctx.currentTime);
        o2.frequency.setValueAtTime(cfg.droneHz[1], ctx.currentTime);
        filt.type = 'lowpass';
        filt.frequency.setValueAtTime(280, ctx.currentTime);
        gain.gain.setValueAtTime(0.001, ctx.currentTime);
        gain.gain.linearRampToValueAtTime(0.045, ctx.currentTime + 0.6);
        o1.connect(filt); o2.connect(filt); filt.connect(gain); gain.connect(compMasterBus || ctx.destination);
        o1.start(); o2.start();
        droneNodes = { ctx: ctx, o1: o1, o2: o2, filt: filt, gain: gain };
      }

      function spawnRipple(tileEl, isCyan) {
        if (!compBall || !compBall.parentElement) { return; }
        var wrap = compBall.parentElement;
        var wRect = wrap.getBoundingClientRect();
        var tRect = tileEl.getBoundingClientRect();
        var rip = document.createElement('span');
        rip.className = isCyan ? 'composer-ripple cyan' : 'composer-ripple';
        rip.style.left = ((tRect.left - wRect.left) + tRect.width * 0.5).toFixed(1) + 'px';
        rip.style.top = ((tRect.top - wRect.top) + tRect.height * 0.35).toFixed(1) + 'px';
        wrap.appendChild(rip);
        setTimeout(function () {
          if (rip.parentElement) { rip.parentElement.removeChild(rip); }
        }, 580);
      }

      var meterDefs = {
        '4/4': { beats: 4, stepMs: 340, accents: [1.0, 0.55, 0.78, 0.55] },
        '3/4': { beats: 3, stepMs: 360, accents: [1.0, 0.52, 0.58] },
        '5/4': { beats: 5, stepMs: 320, accents: [1.0, 0.52, 0.55, 0.82, 0.55] },
        '6/8': { beats: 6, stepMs: 245, accents: [1.0, 0.48, 0.52, 0.80, 0.48, 0.52] },
        '7/8': { beats: 7, stepMs: 235, accents: [1.0, 0.50, 0.78, 0.50, 0.82, 0.50, 0.55] }
      };

      function getMeter() {
        var key = compMeter ? compMeter.value : '4/4';
        return meterDefs[key] || meterDefs['4/4'];
      }

      function strikeTileObj(tile, isCyan, beatWeight, silentVisualOnly) {
        var mode = compFont.value || 'astrolabe';
        var w = typeof beatWeight === 'number' ? beatWeight : 0.85;
        if (!silentVisualOnly) {
          playTileVoice(tile.ch, mode, w);
        }
        var cls = isCyan ? 'composer-hit-cyan' : 'composer-hit';
        tile.el.classList.add(cls);
        spawnRipple(tile.el, isCyan);
        tile.pulse = 0.55 + 0.45 * w;
        var cfg = fontMeta[mode] || fontMeta.astrolabe;
        tile.pivt = (isCyan ? -1 : 1) * cfg.maxPivt * w;
        setTimeout(function () { tile.el.classList.remove(cls); }, 200);
      }

      function wrapWords(str, maxCols) {
        var words = str.split(/\s+/).filter(Boolean);
        if (!words.length) { return ['']; }
        var lines = [];
        var cur = '';
        words.forEach(function (w) {
          if (!cur) { cur = w; }
          else if ((cur + ' ' + w).length <= maxCols) { cur += ' ' + w; }
          else { lines.push(cur); cur = w; }
        });
        if (cur) { lines.push(cur); }
        return lines;
      }

      function countWordSyllables(word) {
        var w = word.toLowerCase().replace(/[^a-z]/g, '');
        if (!w) { return 0; }
        if (w.length <= 3) { return 1; }
        w = w.replace(/(?:[^laeiouy]es|ed|[^laeiouy]e)$/, '').replace(/^y/, '');
        var m = w.match(/[aeiouy]{1,2}/g);
        return m ? Math.max(1, m.length) : 1;
      }

      function hasPersian(str) {
        return /[\u0600-\u06FF]/.test(str);
      }

      function hasJapanese(str) {
        return /[\u3040-\u30FF\u4E00-\u9FFF]/.test(str);
      }

      function countLineSyllables(line) {
        if (hasJapanese(line)) {
          // Authentic Japanese mora count (exclude small yoon kana ゃゅょぁぃぅぇぉ)
          var kana = line.replace(/[^\u3041-\u3096\u30A1-\u30F6\u30FC]/g, '');
          var small = kana.match(/[ゃゅょぁぃぅぇぉャュョァィゥェォ]/g);
          return Math.max(0, kana.length - (small ? small.length : 0));
        }
        return line.split(/\s+/).reduce(function (sum, w) {
          return sum + countWordSyllables(w);
        }, 0);
      }

      function formatCaseLine(text, titleCaps) {
        var cleaned = text.replace(/[^A-Za-z0-9 &,;:'"=?_\-\u0600-\u06FF\u200C\u3040-\u30FF\u4E00-\u9FFF\u3000-\u303F]/g, '').trim();
        if (!cleaned) { return ''; }
        if (hasPersian(cleaned) || hasJapanese(cleaned)) { return cleaned; }
        // When Auto Shift-Cap Initials is unchecked, preserve the writer's own Shift/CAPS punch words!
        if (!titleCaps) { return cleaned; }
        return cleaned.toLowerCase().replace(/(^|[\s"'(\[])([a-z])/g, function (_, pfx, ch) {
          return pfx + ch.toUpperCase();
        });
      }

      function fitComposerSize(text) {
        var lines = text.split('\n');
        var maxCols = Math.max(8, lines.reduce(function (m, l) { return Math.max(m, l.length); }, 0));
        var avail = Math.max(240, compOut.clientWidth - 20);
        // Fixed-pitch 1000x1000 tiles: 1 tile = 1em, so avail / maxCols guarantees zero horizontal scroll!
        var px = Math.max(18, Math.min(56, Math.floor(avail / maxCols)));
        compOut.style.fontSize = px + 'px';
      }

      function setComposerTiles(text, isFramed) {
        activePlainText = text;
        fitComposerSize(text);
        activeTiles = [];
        wordTiles = [];
        frameTiles = [];
        while (compOut.firstChild) {
          compOut.removeChild(compOut.firstChild);
        }
        var lines = text.split('\n');
        lines.forEach(function (line, lineIdx) {
          var isBorderRow = isFramed && (lineIdx === 0 || lineIdx === lines.length - 1);
          for (var i = 0; i < line.length; i++) {
            var ch = line[i];
            var displayCh = ch;
            if (ch === '"' || ch === "'") {
              var prevIsWord = i > 0 && /[A-Za-z?,;:&]/.test(line[i - 1]);
              if (ch === '"') { displayCh = prevIsWord ? '”' : '“'; }
              else { displayCh = prevIsWord ? '’' : '‘'; }
            }
            var sp = document.createElement('span');
            sp.className = 'composer-tile';
            sp.textContent = displayCh;
            compOut.appendChild(sp);
            if (ch !== ' ') {
              var isSideBorder = isFramed && (i < 3 || i >= line.length - 3);
              var tileObj = { el: sp, ch: displayCh, pulse: 0, pivt: 0 };
              (function (tObj, borderFlag) {
                sp.addEventListener('click', function () {
                  touchActivity();
                  ensureComposerAudio();
                  strikeTileObj(tObj, borderFlag, 0.9, false);
                });
                sp.addEventListener('pointerenter', function () {
                  if (compSoundMode && compSoundMode.value === 'trace') {
                    touchActivity();
                    strikeTileObj(tObj, borderFlag, 0.72, false);
                  }
                });
              })(tileObj, isBorderRow || isSideBorder);
              activeTiles.push(tileObj);
              if (isBorderRow || isSideBorder) {
                frameTiles.push(tileObj);
              } else {
                wordTiles.push(tileObj);
              }
            }
          }
          if (lineIdx < lines.length - 1) {
            compOut.appendChild(document.createTextNode('\n'));
          }
        });
      }

      function renderScriptFramed(rawLines, cfg, isRtl, isJp) {
        activePlainText = rawLines.join('\n');
        activeTiles = [];
        wordTiles = [];
        frameTiles = [];
        while (compOut.firstChild) {
          compOut.removeChild(compOut.firstChild);
        }
        var maxChars = Math.max(12, rawLines.reduce(function (m, l) { return Math.max(m, l.length); }, 0));
        var friezeCols = Math.min(24, Math.max(14, Math.ceil(maxChars * (isJp ? 1.35 : 0.72)) + 4));
        if (friezeCols % 2 !== 0) { friezeCols += 1; }
        var avail = Math.max(240, compOut.clientWidth - 28);
        var px = Math.max(13, Math.min(30, Math.floor(avail / (friezeCols + 2))));
        compOut.style.fontSize = px + 'px';

        function makeTileSpan(ch, isBorder) {
          var sp = document.createElement('span');
          sp.className = 'composer-tile';
          sp.textContent = ch;
          var tObj = { el: sp, ch: ch, pulse: 0, pivt: 0 };
          sp.addEventListener('click', function () {
            touchActivity(); ensureComposerAudio(); strikeTileObj(tObj, isBorder, 0.9, false);
          });
          sp.addEventListener('pointerenter', function () {
            if (compSoundMode && compSoundMode.value === 'trace') {
              touchActivity(); strikeTileObj(tObj, isBorder, 0.72, false);
            }
          });
          activeTiles.push(tObj);
          if (isBorder) { frameTiles.push(tObj); } else { wordTiles.push(tObj); }
          return sp;
        }

        var seq = cfg.topSeq || '4$1!2@3#5%6^';
        while (seq.length < friezeCols) { seq += (cfg.topSeq || '4$1!2@3#5%6^'); }

        var box = document.createElement('div');
        box.className = 'composer-script-box';
        if (chkFrame.checked && cfg.topSeq) {
          box.style.width = (friezeCols + 2) + 'em';
          var topRow = document.createElement('div');
          topRow.className = 'composer-script-frieze';
          var topStr = '[' + seq.slice(0, friezeCols) + ']';
          for (var i = 0; i < topStr.length; i++) { topRow.appendChild(makeTileSpan(topStr[i], true)); }
          box.appendChild(topRow);
        }

        rawLines.forEach(function (line, idx) {
          var row = document.createElement('div');
          row.className = 'composer-script-row';
          var side = (cfg.sides && cfg.sides.length) ? cfg.sides[idx % cfg.sides.length] : null;
          if (chkFrame.checked && side) {
            var leftS = document.createElement('span');
            leftS.className = 'composer-script-side';
            leftS.appendChild(makeTileSpan('|', true));
            leftS.appendChild(makeTileSpan(side[0][0], true));
            leftS.appendChild(makeTileSpan(side[0][1], true));
            row.appendChild(leftS);
          }
          var txt = document.createElement('span');
          txt.className = isJp ? 'composer-script-text jp' : 'composer-script-text';
          txt.setAttribute('dir', isRtl ? 'rtl' : 'ltr');
          txt.textContent = line;
          var wObj = { el: txt, ch: line[0] || 'a', pulse: 0, pivt: 0 };
          txt.addEventListener('click', function () {
            touchActivity(); ensureComposerAudio(); strikeTileObj(wObj, false, 0.9, false);
          });
          txt.addEventListener('pointerenter', function () {
            if (compSoundMode && compSoundMode.value === 'trace') {
              touchActivity(); strikeTileObj(wObj, false, 0.75, false);
            }
          });
          wordTiles.push(wObj);
          activeTiles.push(wObj);
          row.appendChild(txt);
          if (chkFrame.checked && side) {
            var rightS = document.createElement('span');
            rightS.className = 'composer-script-side';
            rightS.appendChild(makeTileSpan(side[1][0], true));
            rightS.appendChild(makeTileSpan(side[1][1], true));
            rightS.appendChild(makeTileSpan('|', true));
            row.appendChild(rightS);
          }
          box.appendChild(row);
        });

        if (chkFrame.checked && cfg.topSeq) {
          var botRow = document.createElement('div');
          botRow.className = 'composer-script-frieze';
          var botStr = '{' + seq.slice(0, friezeCols).split('').reverse().join('') + '}';
          for (var j = 0; j < botStr.length; j++) { botRow.appendChild(makeTileSpan(botStr[j], true)); }
          box.appendChild(botRow);
        }
        compOut.appendChild(box);
      }

      function renderComposer() {
        var mode = compFont.value || 'astrolabe';
        var cfg = fontMeta[mode] || fontMeta.astrolabe;
        compOut.style.fontFamily = cfg.family;
        compOut.style.fontPalette = cfg.palette;
        compOut.style.lineHeight = cfg.lineHeight;

        var rawLines = (compInput.value || '').split(/\r?\n/).map(function (l) {
          return formatCaseLine(l, chkDropCaps.checked);
        }).filter(Boolean);
        if (!rawLines.length) { rawLines = ['Pocket Gull']; }

        var joinedAll = rawLines.join(' ');
        var isRtl = hasPersian(joinedAll);
        var isJp = hasJapanese(joinedAll);

        // Update live Haiku / Rubaiyat / Comedy Rule-of-3 pill
        if (compSyllables) {
          if (isRtl) {
            compSyllables.textContent = '✓ Rubáiyát (Persian RTL)';
            compSyllables.classList.add('haiku-match');
          } else {
            var counts = rawLines.map(countLineSyllables);
            var isHaiku = counts.length === 3 && counts[0] === 5 && counts[1] === 7 && counts[2] === 5;
            var isTightPunch = !isHaiku && counts.length === 3 && counts[2] > 0 && counts[2] < counts[0] && counts[2] < counts[1];
            var prefix = isHaiku ? (isJp ? '✓ 俳句 Haiku ' : '✓ Haiku ') : (isTightPunch ? '✓ Tight Punch ' : 'Syllables: ');
            compSyllables.textContent = prefix + counts.join(' · ');
            compSyllables.classList.toggle('haiku-match', isHaiku || isTightPunch);
          }
        }

        if (isRtl || isJp) {
          renderScriptFramed(rawLines, cfg, isRtl, isJp);
          return;
        }

        if (chkQuotes.checked) {
          rawLines[0] = '"' + rawLines[0];
          rawLines[rawLines.length - 1] = rawLines[rawLines.length - 1] + '"';
        }

        if (!chkFrame.checked || mode === 'secession') {
          setComposerTiles(rawLines.join('\n'), false);
          return;
        }

        // Preserve explicit stanza line breaks (wrap only lines longer than 26 tiles)
        var lines = [];
        rawLines.forEach(function (rl) {
          if (rl.length > 26) {
            lines = lines.concat(wrapWords(rl, 22));
          } else {
            lines.push(rl);
          }
        });
        var innerW = Math.max(8, lines.reduce(function (m, l) { return Math.max(m, l.length); }, 0));
        if (innerW % 2 !== 0) { innerW += 1; }
        var totalInner = innerW + 4;
        var seq = cfg.topSeq;
        while (seq.length < totalInner) { seq += cfg.topSeq; }
        var topFrieze = '[' + seq.slice(0, totalInner) + ']';
        var botFrieze = '{' + seq.slice(0, totalInner).split('').reverse().join('') + '}';
        var framed = [topFrieze];
        lines.forEach(function (line, idx) {
          var pad = innerW - line.length;
          var padL = Math.floor(pad / 2);
          var padR = pad - padL;
          var side = cfg.sides[idx % cfg.sides.length];
          framed.push('|' + side[0] + ' '.repeat(padL) + line + ' '.repeat(padR) + side[1] + '|');
        });
        framed.push(botFrieze);
        setComposerTiles(framed.join('\n'), true);
      }

      function syncCompAnim() {
        if (compRaf) {
          cancelAnimationFrame(compRaf);
          compRaf = null;
        }
        if (!chkAnim.checked) {
          compOut.style.fontVariationSettings = '"PULS" 50, "PIVT" 0';
          return;
        }
        var t0 = performance.now();
        function tick(now) {
          var cfg = fontMeta[compFont.value] || fontMeta.astrolabe;
          var elapsed = (now - t0) / 1000.0;
          var phase = elapsed * 2.0 * Math.PI * 0.1;
          var s = Math.sin(phase);
          var puls = 50 + 36 * s;
          var pivt = cfg.maxPivt * Math.sin(phase * 0.5);
          compOut.style.fontVariationSettings = '"PULS" ' + puls.toFixed(1) + ', "PIVT" ' + pivt.toFixed(1);
          // Modulate 0.1 Hz Breath Drone filter in lockstep with PULS!
          if (droneNodes) {
            droneNodes.filt.frequency.setTargetAtTime(220 + 260 * (0.5 + 0.5 * s), droneNodes.ctx.currentTime, 0.08);
          }
          // Decay any clicked/typed tile impulses
          activeTiles.forEach(function (t) {
            if (t.pulse > 0.02) {
              t.pulse *= 0.88;
              t.el.style.fontVariationSettings = '"PULS" ' + (50 + 46 * t.pulse).toFixed(1) + ', "PIVT" ' + (t.pivt * t.pulse).toFixed(1);
            } else if (t.pulse > 0) {
              t.pulse = 0;
              t.el.style.fontVariationSettings = '';
            }
          });
          compRaf = requestAnimationFrame(tick);
        }
        compRaf = requestAnimationFrame(tick);
      }

      function placeBall(ballEl, wrap, t1, t2, prog, arcHeight) {
        var wRect = wrap.getBoundingClientRect();
        var r1 = t1.el.getBoundingClientRect();
        var r2 = t2.el.getBoundingClientRect();
        var x1 = (r1.left - wRect.left) + r1.width * 0.5;
        var y1 = (r1.top - wRect.top) + r1.height * 0.15;
        var x2 = (r2.left - wRect.left) + r2.width * 0.5;
        var y2 = (r2.top - wRect.top) + r2.height * 0.15;
        var lift = Math.sin(prog * Math.PI) * (arcHeight || 26);
        ballEl.style.left = (x1 + (x2 - x1) * prog).toFixed(1) + 'px';
        ballEl.style.top = (y1 + (y2 - y1) * prog - lift).toFixed(1) + 'px';
        // Tactile landing squash (scale 1.35, 0.72) right on contact, stretching cleanly in flight
        var sx = 1.0;
        var sy = 1.0;
        if (prog < 0.14) {
          var k = 1.0 - (prog / 0.14);
          sx = 1.0 + 0.35 * k;
          sy = 1.0 - 0.28 * k;
        } else if (prog > 0.88) {
          var k2 = (prog - 0.88) / 0.12;
          sx = 1.0 + 0.22 * k2;
          sy = 1.0 - 0.18 * k2;
        }
        ballEl.style.transform = 'translate(-50%, -50%) scale(' + sx.toFixed(2) + ', ' + sy.toFixed(2) + ')';
      }

      var stepCursor = 0;

      function syncSoundMode() {
        if (ballRaf) {
          cancelAnimationFrame(ballRaf);
          ballRaf = null;
        }
        stopDrone();
        if (compBall) { compBall.classList.remove('active'); }
        if (compBallCyan) { compBallCyan.classList.remove('active'); }
        if (compStepBtn) { compStepBtn.style.display = 'none'; }

        var sMode = compSoundMode ? compSoundMode.value : 'off';
        if (sMode === 'off' || sMode === 'type' || sMode === 'trace') {
          if (sMode === 'type' || sMode === 'trace') { ensureComposerAudio(); }
          return;
        }
        if (sMode === 'step') {
          ensureComposerAudio();
          stepCursor = 0;
          if (compStepBtn) { compStepBtn.style.display = 'inline-block'; }
          if (compBall && (wordTiles.length || activeTiles.length)) {
            compBall.classList.add('active');
            var sList = wordTiles.length ? wordTiles : activeTiles;
            placeBall(compBall, compBall.parentElement, sList[0], sList[0], 0, 0);
          }
          return;
        }
        if (sMode === 'drone') {
          startDrone();
          if (!chkAnim.checked) {
            chkAnim.checked = true;
            syncCompAnim();
          }
          return;
        }

        touchActivity();
        ensureComposerAudio();
        var isJam = sMode === 'jam';
        var isPoly = sMode === 'poly' && frameTiles.length > 0 && wordTiles.length > 0;
        var goldList = isJam ? [] : (isPoly ? wordTiles : activeTiles);
        var cyanList = (isJam || isPoly) ? (frameTiles.length ? frameTiles : activeTiles) : [];
        if (compBall && goldList.length) { compBall.classList.add('active'); }
        if (compBallCyan && cyanList.length) { compBallCyan.classList.add('active'); }

        var mtr = getMeter();
        var gStepMs = isPoly ? Math.round(mtr.stepMs * 1.35) : mtr.stepMs;
        var cStepMs = isJam ? mtr.stepMs : Math.round(gStepMs * (2 / 3));
        var gIdx = 0;
        var cIdx = 0;
        var loopCount = 0;
        var restUntil = 0;
        var now0 = performance.now();
        var gLast = now0;
        var cLast = now0;
        var wrap = compBall.parentElement;

        if (goldList.length) { strikeTileObj(goldList[0], false, mtr.accents[0], false); }
        if (cyanList.length) { strikeTileObj(cyanList[0], true, mtr.accents[0] * 0.78, false); }

        function ballTick(now) {
          var curMode = compSoundMode ? compSoundMode.value : 'off';
          if (curMode !== 'single' && curMode !== 'poly' && curMode !== 'jam') { return; }

          // 90-second Wind-Chime Auto-Fade (75s -> 90s idle fade to calm stillness)
          var idleSec = (now - lastInteractionAt) / 1000.0;
          if (idleSec >= 90.0) {
            if (compSoundMode) { compSoundMode.value = 'off'; }
            syncSoundMode();
            return;
          } else if (idleSec >= 75.0 && compMasterGain && compAudioCtx) {
            var fade = Math.max(0.001, 1.0 - (idleSec - 75.0) / 15.0);
            compMasterGain.gain.setTargetAtTime(fade, compAudioCtx.currentTime, 0.1);
          }

          var m = getMeter();
          var jamFlag = curMode === 'jam';
          var polyFlag = curMode === 'poly' && frameTiles.length && wordTiles.length;
          var stepG = polyFlag ? Math.round(m.stepMs * 1.35) : m.stepMs;
          var stepC = jamFlag ? m.stepMs : Math.round(stepG * (2 / 3));
          var gList = jamFlag ? [] : (polyFlag ? wordTiles : activeTiles);
          var cList = (jamFlag || polyFlag) ? (frameTiles.length ? frameTiles : activeTiles) : [];

          if (gList.length && compBall && now >= restUntil) {
            var gDt = now - gLast;
            if (gDt >= stepG) {
              gLast = now;
              gIdx = (gIdx + 1) % gList.length;
              if (gIdx === 0) {
                loopCount += 1;
                // Calm 2-beat breathing rest between stanza loops
                restUntil = now + stepG * 2;
              }
              var gW = m.accents[gIdx % m.beats];
              // After loop 1, gently skip ~25% of weak beats for airy Eno-style silence
              var skipGold = loopCount >= 1 && gW < 0.65 && Math.random() < 0.25;
              strikeTileObj(gList[gIdx], false, gW, skipGold);
              gDt = 0;
            }
            var gArc = 14 + 22 * m.accents[gIdx % m.beats];
            placeBall(compBall, wrap, gList[gIdx % gList.length], gList[(gIdx + 1) % gList.length], Math.min(1, gDt / stepG), gArc);
          }

          if (cList.length && compBallCyan) {
            var cDt = now - cLast;
            if (cDt >= stepC) {
              cLast = now;
              cIdx = (cIdx + 1) % cList.length;
              var cW = m.accents[cIdx % m.beats] * 0.78;
              // Generous silence: ~35% of weak frame ornament beats ripple visually without chiming
              var skipCyan = (loopCount >= 1 || jamFlag) && cW < 0.65 && Math.random() < 0.35;
              strikeTileObj(cList[cIdx], true, cW, skipCyan);
              cDt = 0;
            }
            var cArc = 12 + 18 * m.accents[cIdx % m.beats];
            placeBall(compBallCyan, wrap, cList[cIdx % cList.length], cList[(cIdx + 1) % cList.length], Math.min(1, cDt / stepC), cArc);
          }

          ballRaf = requestAnimationFrame(ballTick);
        }
        ballRaf = requestAnimationFrame(ballTick);
      }

      if (compStepBtn) {
        compStepBtn.addEventListener('click', function () {
          var sList = wordTiles.length ? wordTiles : activeTiles;
          if (!sList.length || !compBall) { return; }
          var m = getMeter();
          var tile = sList[stepCursor % sList.length];
          strikeTileObj(tile, false, m.accents[stepCursor % m.beats]);
          placeBall(compBall, compBall.parentElement, tile, tile, 0, 0);
          stepCursor = (stepCursor + 1) % sList.length;
        });
      }

      // Live Typing Synthesizer: every keystroke plays its musical note & illuminates the newly typed tile!
      compInput.addEventListener('keydown', function (ev) {
        touchActivity();
        var sMode = compSoundMode ? compSoundMode.value : 'off';
        if (sMode === 'off') { return; }
        if (ev.key === 'Backspace' || ev.key === ' ' || ev.key.length === 1) {
          playTileVoice(ev.key, compFont.value || 'astrolabe');
          setTimeout(function () {
            if (wordTiles.length) {
              var lastT = wordTiles[wordTiles.length - 1];
              lastT.el.classList.add('composer-hit');
              lastT.pulse = 1.0;
              setTimeout(function () { lastT.el.classList.remove('composer-hit'); }, 220);
            }
          }, 15);
        }
      });

      [compInput, compFont, chkFrame, chkDropCaps, chkQuotes].forEach(function (el) {
        el.addEventListener('input', renderComposer);
        el.addEventListener('change', renderComposer);
      });
      chkAnim.addEventListener('change', syncCompAnim);
      compFont.addEventListener('change', function () {
        syncCompAnim();
        if (compSoundMode && compSoundMode.value === 'drone') { startDrone(); }
      });
      if (compSoundMode) {
        compSoundMode.addEventListener('change', syncSoundMode);
      }
      if (compMeter) {
        compMeter.addEventListener('change', function () {
          if (compSoundMode && (compSoundMode.value === 'single' || compSoundMode.value === 'poly' || compSoundMode.value === 'jam')) {
            syncSoundMode();
          }
        });
      }

      var poetryPresets = {
        haiku: 'Warm cedar lantern\nHush, listen to the quiet\nWhere does starlight rest?',
        jp_haiku: 'ふるいけや\nかわずとびこむ\nみずのおと',
        rubaiyat: 'در کارگه کوزه‌گری رفتم دوش\nدیدم دو هزار کوزه گویا و خموش',
        comedy: 'i bought a smart clock,\nit judges my bedtime:\nstill LATE?'
      };
      var presetBtns = Array.prototype.slice.call(document.querySelectorAll('.comp-preset-btn'));
      function activatePreset(btn) {
        var key = btn.getAttribute('data-preset');
        presetBtns.forEach(function (b) {
          var on = b === btn;
          b.classList.toggle('active', on);
          b.setAttribute('aria-checked', on ? 'true' : 'false');
          b.setAttribute('tabindex', on ? '0' : '-1');
        });
        if (poetryPresets[key]) {
          compInput.value = poetryPresets[key];
          if (key === 'haiku' || key === 'jp_haiku') {
            compFont.value = 'kumiko';
            chkDropCaps.checked = true;
            if (compMeter) { compMeter.value = '5/4'; }
          } else if (key === 'rubaiyat') {
            compFont.value = 'astrolabe';
            chkDropCaps.checked = false;
            if (compMeter) { compMeter.value = '7/8'; }
          } else if (key === 'comedy') {
            compFont.value = 'astrolabe';
            chkDropCaps.checked = false; // Preserve manual ALL-CAPS punch word!
            if (compMeter) { compMeter.value = '3/4'; }
          }
          renderComposer();
          syncCompAnim();
        }
      }
      presetBtns.forEach(function (btn, idx) {
        btn.addEventListener('click', function () { activatePreset(btn); });
        btn.addEventListener('keydown', function (ev) {
          if (ev.key === 'ArrowRight' || ev.key === 'ArrowDown') {
            ev.preventDefault();
            var next = presetBtns[(idx + 1) % presetBtns.length];
            activatePreset(next);
            next.focus();
          } else if (ev.key === 'ArrowLeft' || ev.key === 'ArrowUp') {
            ev.preventDefault();
            var prev = presetBtns[(idx - 1 + presetBtns.length) % presetBtns.length];
            activatePreset(prev);
            prev.focus();
          }
        });
      });

      if (compCopy) {
        compCopy.addEventListener('click', function () {
          if (navigator.clipboard && activePlainText) {
            navigator.clipboard.writeText(activePlainText).then(function () {
              compCopy.textContent = '✓ Copied!';
              setTimeout(function () { compCopy.textContent = 'Copy Typeset Text'; }, 1600);
            });
          }
        });
      }

      renderComposer();
      syncCompAnim();
      window.addEventListener('resize', function () {
        if (activePlainText) { fitComposerSize(activePlainText); }
      });
    }

    // Variable-COLR PULS & PIVT Live Sliders + Opt-in 0.1 Hz Calm Breath/Orbit
    var vfTargets = {
      secession: secStage ? [secStage] : [],
      kumiko: Array.prototype.slice.call(kumStages),
      astrolabe: astStage ? [astStage] : []
    };
    var vfLoops = {};

    document.querySelectorAll('.vf-controls').forEach(function (ctrl) {
      var group = ctrl.getAttribute('data-vf-group');
      var targets = vfTargets[group] || [];
      var pulsInput = ctrl.querySelector('input[data-axis="PULS"]');
      var pivtInput = ctrl.querySelector('input[data-axis="PIVT"]');
      var pulsOut = ctrl.querySelector('span[data-val="PULS"]');
      var pivtOut = ctrl.querySelector('span[data-val="PIVT"]');
      var breathBtn = ctrl.querySelector('.vf-breath-btn');
      if (!pulsInput || !pivtInput || !targets.length) {
        return;
      }

      function applyAxes(puls, pivt) {
        var fvs = '"PULS" ' + puls.toFixed(1) + ', "PIVT" ' + pivt.toFixed(1);
        targets.forEach(function (el) {
          el.style.fontVariationSettings = fvs;
        });
        if (pulsOut) { pulsOut.textContent = String(Math.round(puls)); }
        if (pivtOut) { pivtOut.textContent = String(Math.round(pivt)) + '°'; }
      }

      function stopBreath() {
        if (vfLoops[group]) {
          cancelAnimationFrame(vfLoops[group]);
          vfLoops[group] = null;
        }
        if (breathBtn) {
          breathBtn.classList.remove('active');
          breathBtn.setAttribute('aria-pressed', 'false');
          breathBtn.textContent = group === 'astrolabe' ? '▶ Calm Orbit (0.1 Hz)' : '▶ Calm Breath (0.1 Hz)';
        }
      }

      pulsInput.addEventListener('input', function () {
        stopBreath();
        applyAxes(parseFloat(pulsInput.value), parseFloat(pivtInput.value));
      });
      pivtInput.addEventListener('input', function () {
        stopBreath();
        applyAxes(parseFloat(pulsInput.value), parseFloat(pivtInput.value));
      });

      if (breathBtn) {
        breathBtn.addEventListener('click', function () {
          if (vfLoops[group]) {
            stopBreath();
            return;
          }
          var maxPivt = parseFloat(pivtInput.max) || 45;
          breathBtn.classList.add('active');
          breathBtn.setAttribute('aria-pressed', 'true');
          breathBtn.textContent = '■ Pause';
          var t0 = performance.now();
          function tick(now) {
            var elapsed = (now - t0) / 1000.0;
            // 0.1 Hz (10-second cycle) calm Mayer-wave oscillation
            var phase = elapsed * 2.0 * Math.PI * 0.1;
            var puls = 50 + 38 * Math.sin(phase);
            var pivt = maxPivt * 0.85 * Math.sin(phase * 0.5);
            pulsInput.value = String(Math.round(puls));
            pivtInput.value = String(Math.round(pivt));
            applyAxes(puls, pivt);
            vfLoops[group] = requestAnimationFrame(tick);
          }
          vfLoops[group] = requestAnimationFrame(tick);
        });
      }
    });

    // GearHead Groovy 2 (GearArts 5-Axis 3D Turned-Gear & Rising Paint-Bucket COLR VF)
    var ghStage = document.getElementById('gearheadTester');
    var ghCard = document.querySelector('.specimen-gearhead');
    var ghBtns = document.querySelectorAll('.gh-pal-btn');
    var ghCtrls = document.getElementById('gearheadControls');
    var ghAnimBtn = document.getElementById('gearheadAnimBtn');

    ghBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        ghBtns.forEach(function (b) {
          b.classList.remove('active');
          b.setAttribute('aria-pressed', 'false');
        });
        btn.classList.add('active');
        btn.setAttribute('aria-pressed', 'true');
        var pal = btn.getAttribute('data-palette');
        var bg = btn.getAttribute('data-bg');
        if (ghStage && pal) {
          ghStage.style.fontPalette = pal;
        }
        if (ghCard && bg) {
          ghCard.style.background = bg;
        }
      });
    });

    if (ghStage && ghCtrls) {
      var ghAxes = { GEAR: 95, DPTH: 85, FILL: 62, SPIN: 0, TORQ: 6 };
      var ghRaf = null;
      var ghInputs = ghCtrls.querySelectorAll('input[data-gh-axis]');

      function applyGearheadAxes() {
        ghStage.style.fontVariationSettings =
          '"GEAR" ' + ghAxes.GEAR.toFixed(1) +
          ', "DPTH" ' + ghAxes.DPTH.toFixed(1) +
          ', "FILL" ' + ghAxes.FILL.toFixed(1) +
          ', "SPIN" ' + ghAxes.SPIN.toFixed(1) +
          ', "TORQ" ' + ghAxes.TORQ.toFixed(1);
        ghInputs.forEach(function (inp) {
          var tag = inp.getAttribute('data-gh-axis');
          var out = ghCtrls.querySelector('span[data-gh-val="' + tag + '"]');
          if (!out || ghAxes[tag] === undefined) { return; }
          var v = Math.round(ghAxes[tag]);
          if (tag === 'FILL') {
            out.textContent = v + '%';
          } else if (tag === 'SPIN') {
            out.textContent = v + '°';
          } else if (tag === 'TORQ') {
            out.textContent = (v > 0 ? '+' : '') + v + '°';
          } else {
            out.textContent = String(v);
          }
        });
      }

      function stopGearheadAnim() {
        if (ghRaf) {
          cancelAnimationFrame(ghRaf);
          ghRaf = null;
        }
        if (ghAnimBtn) {
          ghAnimBtn.classList.remove('active');
          ghAnimBtn.setAttribute('aria-pressed', 'false');
          ghAnimBtn.textContent = '▶ Rain & Gear Train (0.1 Hz)';
        }
      }

      ghInputs.forEach(function (inp) {
        inp.addEventListener('input', function () {
          stopGearheadAnim();
          var tag = inp.getAttribute('data-gh-axis');
          ghAxes[tag] = parseFloat(inp.value) || 0;
          applyGearheadAxes();
        });
      });

      if (ghAnimBtn) {
        ghAnimBtn.addEventListener('click', function () {
          if (ghRaf) {
            stopGearheadAnim();
            return;
          }
          ghAnimBtn.classList.add('active');
          ghAnimBtn.setAttribute('aria-pressed', 'true');
          ghAnimBtn.textContent = '■ Pause Gear Train';
          var t0 = performance.now();
          function tickGh(now) {
            var elapsed = (now - t0) / 1000.0;
            var phase = elapsed * 2.0 * Math.PI * 0.1; // 0.1 Hz calm cycle
            ghAxes.FILL = 52 + 44 * Math.sin(phase);
            ghAxes.SPIN = (elapsed * 18.0) % 100.0;
            ghAxes.TORQ = 11 * Math.sin(phase * 0.5);
            ghInputs.forEach(function (inp) {
              var tag = inp.getAttribute('data-gh-axis');
              if (ghAxes[tag] !== undefined) {
                inp.value = String(Math.round(ghAxes[tag]));
              }
            });
            applyGearheadAxes();
            ghRaf = requestAnimationFrame(tickGh);
          }
          ghRaf = requestAnimationFrame(tickGh);
        });
      }
    }

    // Post-Checkout Instant ZIP Delivery Handler (?paid=1&tier=...&session_id=...)
    var params = new URLSearchParams(window.location.search);
    if (params.get('paid') === '1') {
      var tier = params.get('tier') || 'artisan_duo_patron';
      var sessionId = params.get('session_id') || '';
      var bundles = {
        botanica_pro: {
          title: 'PocketGull Botanica™ v3 — Herbarium Pro Pack Ready!',
          zip: 'fonts/foundry/PocketGull-Botanica-Pro-v4.0.0.zip',
          btn: '⬇ Download Botanica v3 Pro Pack (.ZIP)'
        },
        kinpaku_pro: {
          title: 'PocketGull Kinpaku™ (金箔) — 24k Gold COLR Pro Pack Ready!',
          zip: 'fonts/foundry/PocketGull-Kinpaku-Pro-v4.0.0.zip',
          btn: '⬇ Download Kinpaku 24k Gold Pro Pack (.ZIP)'
        },
        kintsugi_pro: {
          title: 'PocketGull Kinpaku™ (金箔) — 24k Gold COLR Pro Pack Ready!',
          zip: 'fonts/foundry/PocketGull-Kinpaku-Pro-v4.0.0.zip',
          btn: '⬇ Download Kinpaku 24k Gold Pro Pack (.ZIP)'
        },
        secession_pro: {
          title: 'PocketGull Secession™ — 1897 Carved Tile COLR Pro Pack Ready!',
          zip: 'fonts/foundry/PocketGull-Secession-Pro-v4.0.0.zip',
          btn: '⬇ Download Secession COLR Pro Pack (.ZIP)'
        },
        kumiko_pro: {
          title: 'PocketGull Kumiko™ (組子) — Japanese Wood-Lattice COLR Pro Pack Ready!',
          zip: 'fonts/foundry/PocketGull-Kumiko-Pro-v4.0.0.zip',
          btn: '⬇ Download Kumiko Lattice Pro Pack (.ZIP)'
        },
        gearhead_groovy_2: {
          title: 'GearHead Groovy™ 2 (GearArts LLC) — 5-Axis 3D Gear & Paint-Bucket Pro Pack Ready!',
          zip: 'fonts/foundry/GearArts-GearHead-Groovy-2-Pro-v2.0.0.zip',
          btn: '⬇ Download GearHead Groovy 2 Pro Pack (.ZIP)',
          license: 'fonts/foundry/GEARARTS_COMMERCIAL_FOUNDRY_LICENSE.txt',
          licenseLabel: 'View GearArts Commercial EULA (.TXT) ↗',
          eyebrow: '✓ Stripe Payment Confirmed • GearArts LLC Commercial Studio License'
        },
        v4_pro_kit: {
          title: 'PocketGull™ v4.0 Pro Web & Desktop Kit (All 39 Fonts + CSS) Ready!',
          zip: 'fonts/foundry/PocketGull-v4-Pro-Web-Desktop-Kit-v4.0.0.zip',
          btn: '⬇ Download Complete v4.0 Pro Web & Desktop Kit (.ZIP)'
        },
        artisan_duo_patron: {
          title: 'PocketGull Artisan Duo™ & Patron Pass Ready!',
          zip: 'fonts/foundry/PocketGull-Artisan-Pro-Pack-v4.0.0.zip',
          btn: '⬇ Download Complete Artisan Duo Suite (.ZIP)'
        },
        foundry_agency: {
          title: 'PocketGull Unlimited Agency Suite & Warranty Ready!',
          zip: 'fonts/foundry/PocketGull-Artisan-Pro-Pack-v4.0.0.zip',
          btn: '⬇ Download Unlimited Agency Suite (.ZIP)'
        }
      };

      var cfg = bundles[tier] || bundles.artisan_duo_patron;
      var banner = document.getElementById('paidDeliveryBanner');
      var eyebrowEl = document.getElementById('paidEyebrow');
      var titleEl = document.getElementById('paidTitle');
      var metaEl = document.getElementById('paidMeta');
      var linkEl = document.getElementById('paidDownloadLink');
      var licenseEl = document.getElementById('paidLicenseLink');

      if (banner && titleEl && linkEl) {
        if (eyebrowEl && cfg.eyebrow) {
          eyebrowEl.textContent = cfg.eyebrow;
        }
        titleEl.textContent = cfg.title;
        linkEl.setAttribute('href', cfg.zip);
        linkEl.textContent = cfg.btn;
        if (licenseEl && cfg.license) {
          licenseEl.setAttribute('href', cfg.license);
          if (cfg.licenseLabel) {
            licenseEl.textContent = cfg.licenseLabel;
          }
        }
        if (metaEl && /^cs_(live|test)_[A-Za-z0-9_]+$/.test(sessionId)) {
          metaEl.textContent = 'Stripe Session Reference: ' + sessionId + ' • Perpetual Commercial Studio EULA & Collector Folio included inside archive.';
        }
        banner.classList.add('visible');
      }
    }
  });
})();
