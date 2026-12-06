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
      var titleEl = document.getElementById('paidTitle');
      var metaEl = document.getElementById('paidMeta');
      var linkEl = document.getElementById('paidDownloadLink');

      if (banner && titleEl && linkEl) {
        titleEl.textContent = cfg.title;
        linkEl.setAttribute('href', cfg.zip);
        linkEl.textContent = cfg.btn;
        if (metaEl && /^cs_(live|test)_[A-Za-z0-9_]+$/.test(sessionId)) {
          metaEl.textContent = 'Stripe Session Reference: ' + sessionId + ' • Perpetual Commercial Studio EULA & Eco-Ink Attestation included inside archive.';
        }
        banner.classList.add('visible');
      }
    }
  });
})();
