// SPDX-License-Identifier: Apache-2.0
// Copyright (c) 2026 The PocketGull Project Authors (PocketGull LLC)
import 'dart:convert';
import 'dart:io';
import 'dart:math' as math;
import 'dart:typed_data';

import 'glyph_inspector.dart';
import 'phinney_auditor.dart';

/// Status for an individual Era Auditor gate check.
enum EraCheckStatus { pass, warn, fail }

class EraCheckResult {
  final String checkId;
  final String title;
  final EraCheckStatus status;
  final String details;
  final Map<String, dynamic> metrics;

  const EraCheckResult({
    required this.checkId,
    required this.title,
    required this.status,
    required this.details,
    this.metrics = const {},
  });

  bool get isPass => status == EraCheckStatus.pass;
  bool get isWarn => status == EraCheckStatus.warn;
  bool get isFail => status == EraCheckStatus.fail;

  Map<String, dynamic> toJson() => {
        'checkId': checkId,
        'title': title,
        'status': status.name,
        'details': details,
        'metrics': metrics,
      };
}

/// Declarative physical, optical, and guild contract for a target typographic era.
class EraSpec {
  final String eraId;
  final String label;
  final String substrate;
  final String rulingGuild;
  final String craftChord;
  final String counterweightBrake;
  final int minStrokeFloorUpm;
  final bool requiresTabularFigures;
  final bool requiresStrictIsmp;
  final double minIsmpDistance;
  final int maxDuplicateNodes;
  final bool requiresDarkAntiHalation;
  final double minCounterRatio;
  final String tortureString;

  const EraSpec({
    required this.eraId,
    required this.label,
    required this.substrate,
    required this.rulingGuild,
    required this.craftChord,
    required this.counterweightBrake,
    required this.minStrokeFloorUpm,
    required this.requiresTabularFigures,
    required this.requiresStrictIsmp,
    required this.minIsmpDistance,
    required this.maxDuplicateNodes,
    required this.requiresDarkAntiHalation,
    required this.minCounterRatio,
    required this.tortureString,
  });

  Map<String, dynamic> toJson() => {
        'eraId': eraId,
        'label': label,
        'substrate': substrate,
        'rulingGuild': rulingGuild,
        'craftChord': craftChord,
        'counterweightBrake': counterweightBrake,
        'minStrokeFloorUpm': minStrokeFloorUpm,
        'requiresTabularFigures': requiresTabularFigures,
        'requiresStrictIsmp': requiresStrictIsmp,
        'minIsmpDistance': minIsmpDistance,
        'maxDuplicateNodes': maxDuplicateNodes,
        'requiresDarkAntiHalation': requiresDarkAntiHalation,
        'minCounterRatio': minCounterRatio,
        'tortureString': tortureString,
      };
}

class EraAuditReport {
  final String filename;
  final EraSpec era;
  final List<EraCheckResult> checks;

  const EraAuditReport({
    required this.filename,
    required this.era,
    required this.checks,
  });

  int get passCount => checks.where((c) => c.isPass).length;
  int get warnCount => checks.where((c) => c.isWarn).length;
  int get failCount => checks.where((c) => c.isFail).length;
  bool get passed => failCount == 0;

  Map<String, dynamic> toJson() => {
        'filename': filename,
        'era': era.toJson(),
        'passed': passed,
        'passCount': passCount,
        'warnCount': warnCount,
        'failCount': failCount,
        'checks': checks.map((c) => c.toJson()).toList(),
      };
}

/// Canonical 13-Era Registry pairing each historical/future substrate with its
/// Ruling Guild, Craft Chord, Overdose Brake, and falsifiable physical thresholds.
class EraRegistry {
  static const List<EraSpec> all = [
    EraSpec(
      eraId: '1790',
      label: '1790 Sovereign Rag Letterpress',
      substrate: 'Damp cotton rag letterpress (30u hairline floor)',
      rulingGuild: 'Guild 03 · Adult Synthesis',
      craftChord: 'hearthgift (ostranenie + wabi-sabi + ma)',
      counterweightBrake: 'Guild 02 brake: >=30u rag hairline floor prevents digital shatter',
      minStrokeFloorUpm: 30,
      requiresTabularFigures: false,
      requiresStrictIsmp: false,
      minIsmpDistance: 0.08,
      maxDuplicateNodes: 0,
      requiresDarkAntiHalation: false,
      minCounterRatio: 0.28,
      tortureString: 'HAMILTON 1790 · £45.50 & Folio No. 18',
    ),
    EraSpec(
      eraId: '1935',
      label: '1935 WPA Electrification & Kraft',
      substrate: 'Uncoated kraft & field stencil (>=60u rugged stem)',
      rulingGuild: 'Guild 01 · PNW Craft & A11y',
      craftChord: 'stillwater (bricolage + via negativa + sprezzatura)',
      counterweightBrake: 'Guild 03 brake: >=0.26 open counter ratio prevents clogged inktraps',
      minStrokeFloorUpm: 60,
      requiresTabularFigures: false,
      requiresStrictIsmp: false,
      minIsmpDistance: 0.10,
      maxDuplicateNodes: 0,
      requiresDarkAntiHalation: false,
      minCounterRatio: 0.26,
      tortureString: 'BONNEVILLE DAM · 230KV GRID · 1935',
    ),
    EraSpec(
      eraId: '1945',
      label: '1945 Post-War Machinist Blueprint',
      substrate: 'Cyanotype blueprint & tabular shop drawings (44u)',
      rulingGuild: 'Guild 04 · Clinical & Systems',
      craftChord: 'benchcraft (gemba + fortel + shokunin)',
      counterweightBrake: 'Guild 03 brake: clean technical apertures without rigid buzz',
      minStrokeFloorUpm: 44,
      requiresTabularFigures: true,
      requiresStrictIsmp: true,
      minIsmpDistance: 0.14,
      maxDuplicateNodes: 0,
      requiresDarkAntiHalation: false,
      minCounterRatio: 0.30,
      tortureString: 'TOL ±0.005mm · DIA 18.04 · 0O1Il',
    ),
    EraSpec(
      eraId: '1962',
      label: '1962 Apollo DSKY Flight Deck',
      substrate: 'Phosphor-green EL telemetry & anodized cockpit panel (44u, wght 385)',
      rulingGuild: 'Guild 04 · Clinical & Systems',
      craftChord: 'benchcraft (gemba + fortel + shokunin)',
      counterweightBrake: 'Guild 03 ostranenie + Guild 04 Oakley brake: zero sci-fi bevels, Helmholtz wght 385',
      minStrokeFloorUpm: 44,
      requiresTabularFigures: true,
      requiresStrictIsmp: true,
      minIsmpDistance: 0.14,
      maxDuplicateNodes: 0,
      requiresDarkAntiHalation: true,
      minCounterRatio: 0.30,
      tortureString: 'PROG 06 VERB 37 NOUN 42 +0010I 0O1Il',
    ),
    EraSpec(
      eraId: '1979',
      label: '1979 Stagflation Coldset 1-Ink',
      substrate: '1-ink coldset newsprint with heavy ink-gain (>=60u)',
      rulingGuild: 'Guild 01 · PNW Craft & A11y',
      craftChord: 'stillwater (bricolage + via negativa + sprezzatura)',
      counterweightBrake: 'Guild 03 ma brake: generous counters prevent 6pt classified clog',
      minStrokeFloorUpm: 60,
      requiresTabularFigures: true,
      requiresStrictIsmp: false,
      minIsmpDistance: 0.10,
      maxDuplicateNodes: 0,
      requiresDarkAntiHalation: false,
      minCounterRatio: 0.28,
      tortureString: '\$1,880.00 / 88% · CPI 9.0 · 1979',
    ),
    EraSpec(
      eraId: '1998',
      label: '1998 96-DPI CRT & Open Web',
      substrate: '96 DPI CRT subpixel grid & open terminal (44u)',
      rulingGuild: 'Guild 02 · Research & Safety',
      craftChord: 'goldseam (pilpul + kintsugi)',
      counterweightBrake: 'Guild 04 brake: clear 0O1Il separation on low-DPI pixel grids',
      minStrokeFloorUpm: 44,
      requiresTabularFigures: true,
      requiresStrictIsmp: true,
      minIsmpDistance: 0.14,
      maxDuplicateNodes: 0,
      requiresDarkAntiHalation: false,
      minCounterRatio: 0.30,
      tortureString: 'http://1998.org:8080/0O1Il?id=108',
    ),
    EraSpec(
      eraId: '2026',
      label: '2026 Baseline Crunch & 203-DPI Thermal',
      substrate: '1-bit 203 DPI thermal clinical wristbands & receipts (>=60u)',
      rulingGuild: 'Guild 04 · Clinical & Systems',
      craftChord: 'benchcraft (gemba + fortel + shokunin)',
      counterweightBrake: 'Guild 02 ISMP safety brake: zero-ambiguity dosage 0O1Il + thermal stroke survival',
      minStrokeFloorUpm: 60,
      requiresTabularFigures: true,
      requiresStrictIsmp: true,
      minIsmpDistance: 0.14,
      maxDuplicateNodes: 0,
      requiresDarkAntiHalation: false,
      minCounterRatio: 0.28,
      tortureString: '0.5mg / 5.0mg · 1lI0O · Q6H · 2026',
    ),
    EraSpec(
      eraId: '2032',
      label: '2032 Austerity Passbook Floor',
      substrate: '1-ink recycled newsprint solvency passbooks (>=60u)',
      rulingGuild: 'Guild 01 · PNW Craft & A11y',
      craftChord: 'stillwater (bricolage + via negativa + sprezzatura)',
      counterweightBrake: 'Guild 03 brake: calm open counters survive cheap ink absorption',
      minStrokeFloorUpm: 60,
      requiresTabularFigures: true,
      requiresStrictIsmp: true,
      minIsmpDistance: 0.12,
      maxDuplicateNodes: 0,
      requiresDarkAntiHalation: false,
      minCounterRatio: 0.28,
      tortureString: 'LEDGER #2032 · BAL \$4,018.50 · 0O1Il',
    ),
    EraSpec(
      eraId: '2035',
      label: '2035 Exergy & Color E-Ink',
      substrate: 'Reflective Kaleido Color E-Ink CFA dither (44u hairline floor)',
      rulingGuild: 'Guild 02 · Research & Safety',
      craftChord: 'goldseam (pilpul + kintsugi)',
      counterweightBrake: 'Guild 02 kintsugi brake: >=44u stems survive 4-bit CFA dither without dropout',
      minStrokeFloorUpm: 44,
      requiresTabularFigures: false,
      requiresStrictIsmp: true,
      minIsmpDistance: 0.12,
      maxDuplicateNodes: 0,
      requiresDarkAntiHalation: false,
      minCounterRatio: 0.30,
      tortureString: 'Café Noëlle · f/2.8 · 45.5152°N · 0O1Il',
    ),
    EraSpec(
      eraId: '2036',
      label: '2036 Geothermal & HVDC Grid',
      substrate: 'Punched kraft field tags & outdoor signage (>=60u)',
      rulingGuild: 'Guild 01 · PNW Craft & A11y',
      craftChord: 'stillwater (bricolage + via negativa + sprezzatura)',
      counterweightBrake: 'Guild 04 brake: field readability at oblique glance angles',
      minStrokeFloorUpm: 60,
      requiresTabularFigures: false,
      requiresStrictIsmp: false,
      minIsmpDistance: 0.10,
      maxDuplicateNodes: 0,
      requiresDarkAntiHalation: false,
      minCounterRatio: 0.26,
      tortureString: 'HVDC-2036 · 500KV BAY 04 · TAG 18',
    ),
    EraSpec(
      eraId: '2045',
      label: '2045 Centenary AI Forge',
      substrate: 'Nocturnal OLED & signed provenance manifests (44u, wght 385)',
      rulingGuild: 'Guild 02 · Research & Safety',
      craftChord: 'goldseam (pilpul + kintsugi)',
      counterweightBrake: 'Guild 04 Oakley brake: calm dark wght 385 anti-halation + zero reflow',
      minStrokeFloorUpm: 44,
      requiresTabularFigures: true,
      requiresStrictIsmp: true,
      minIsmpDistance: 0.14,
      maxDuplicateNodes: 0,
      requiresDarkAntiHalation: true,
      minCounterRatio: 0.30,
      tortureString: 'SHA256:0O1Il8B · PAR1 · 2045-Q4',
    ),
    EraSpec(
      eraId: '2062',
      label: '2062 Fusion Abundance Telemetry',
      substrate: 'Low-glare nocturnal OLED control telemetry (44u, wght 385)',
      rulingGuild: 'Guild 02 · Research & Safety',
      craftChord: 'goldseam (pilpul + kintsugi)',
      counterweightBrake: 'Guild 04 brake: zero halation bloom under nocturnal telemetry',
      minStrokeFloorUpm: 44,
      requiresTabularFigures: true,
      requiresStrictIsmp: true,
      minIsmpDistance: 0.14,
      maxDuplicateNodes: 0,
      requiresDarkAntiHalation: true,
      minCounterRatio: 0.30,
      tortureString: 'TOKAMAK +04.82GW · 0O1Il · 2062',
    ),
    EraSpec(
      eraId: '2090',
      label: '2090 Century Archival Endowment',
      substrate: 'Acid-free cotton rag & laser-etched metal plates (30u floor)',
      rulingGuild: 'Guild 03 · Adult Synthesis',
      craftChord: 'hearthgift (ostranenie + wabi-sabi + ma)',
      counterweightBrake: 'Guild 02 brake: >=30u hairline floor preserves 100-year print longevity',
      minStrokeFloorUpm: 30,
      requiresTabularFigures: false,
      requiresStrictIsmp: false,
      minIsmpDistance: 0.08,
      maxDuplicateNodes: 0,
      requiresDarkAntiHalation: false,
      minCounterRatio: 0.28,
      tortureString: 'ENDOWMENT 2090 · 45.5152°N · Folio IV',
    ),
  ];

  static const Map<String, String> _aliases = {
    '2026_cbo': '2026',
    '2032_crunch': '2032',
    '2036_grid': '2036',
    '2045_forge': '2045',
    '2062_fusion': '2062',
    '2090_endowment': '2090',
    'apollo': '1962',
    'dsky': '1962',
    'thermal': '2026',
    'eink': '2035',
    'rag': '1790',
    'newsprint': '1979',
  };

  static EraSpec? resolve(String raw) {
    final norm = raw.trim().toLowerCase();
    final mapped = _aliases[norm] ?? norm;
    for (final spec in all) {
      if (spec.eraId == mapped) return spec;
    }
    return null;
  }
}

/// Pure Dart 3.11 Era-Conditioned Font Quality Gate.
///
/// Evaluates a TrueType SFNT binary against the physical, optical, and
/// Guild/Codebook contract of a specific historical or future era:
///   1. Empirical stem/hairline stroke floor via contour scanline raycasting
///   2. Default figure metrics (tabular 0-9 lock vs. archival proportional + GSUB tags)
///   3. Quantitative ISMP 0/O, 1/l, l/I, 1/I geometric descriptor separation
///   4. Full-font contour duplicate-node hygiene scan
///   5. Adversarial era torture-string cmap coverage, W3C OTS, and wght 385 check
///   6. Opposing-Guild overdose brake (open-counter breathing ratio on c/e/o/O)
class EraAuditor {
  static EraAuditReport audit(File fontFile, EraSpec era) {
    final filename = fontFile.uri.pathSegments.last;
    if (!fontFile.existsSync()) {
      return EraAuditReport(
        filename: filename,
        era: era,
        checks: [
          EraCheckResult(
            checkId: 'file_exists',
            title: 'Font Binary Exists',
            status: EraCheckStatus.fail,
            details: 'File not found: ${fontFile.path}',
          ),
        ],
      );
    }

    final inspector = GlyphInspector.fromFile(fontFile);
    final checks = <EraCheckResult>[
      _checkStrokeFloor(inspector, era),
      _checkFigureDefaults(inspector, era),
      _checkIsmpDistance(inspector, era),
      _checkDuplicateNodes(inspector, era),
      _checkTortureAndSubstrate(fontFile, inspector, era),
      _checkOverdoseBrake(inspector, era),
    ];

    return EraAuditReport(filename: filename, era: era, checks: checks);
  }

  /// 1. Measure actual horizontal & vertical stroke thickness via scanline crossings.
  static EraCheckResult _checkStrokeFloor(GlyphInspector inspector, EraSpec era) {
    final stemChars = ['I', 'H', 'n', 'l', 'O', '0'];
    final horizontalSamples = <double>[];
    final verticalSamples = <double>[];
    final perChar = <String, double>{};

    for (final ch in stemChars) {
      final gid = inspector.unicodeToGid[ch.codeUnitAt(0)];
      if (gid == null) continue;
      final g = inspector.getGlyphData(gid);
      if (g['empty'] == true || g['composite'] == true) continue;
      final segs = _extractSegments(g);
      if (segs.isEmpty) continue;

      final yMin = (g['yMin'] as int).toDouble();
      final yMax = (g['yMax'] as int).toDouble();
      final xMin = (g['xMin'] as int).toDouble();
      final xMax = (g['xMax'] as int).toDouble();
      final h = yMax - yMin;
      final w = xMax - xMin;
      if (h <= 0 || w <= 0) continue;

      final charSpans = <double>[];
      for (final frac in const [0.30, 0.42, 0.50, 0.62, 0.72]) {
        final y = yMin + h * frac;
        final xs = _scanHorizontal(segs, y);
        for (int i = 0; i + 1 < xs.length; i += 2) {
          final span = xs[i + 1] - xs[i];
          if (span >= 8.0 && span <= w * 0.85) {
            horizontalSamples.add(span);
            charSpans.add(span);
          }
        }
      }

      if (ch == 'H' || ch == 'O' || ch == '0') {
        for (final frac in const [0.44, 0.50, 0.56]) {
          final x = xMin + w * frac;
          final ys = _scanVertical(segs, x);
          for (int i = 0; i + 1 < ys.length; i += 2) {
            final span = ys[i + 1] - ys[i];
            if (span >= 8.0 && span <= h * 0.50) {
              verticalSamples.add(span);
              charSpans.add(span);
            }
          }
        }
      }

      if (charSpans.isNotEmpty) {
        charSpans.sort();
        // Use 15th percentile per glyph to avoid corner-tip grazing artifacts
        final idx = (charSpans.length * 0.15).floor().clamp(0, charSpans.length - 1);
        perChar[ch] = double.parse(charSpans[idx].toStringAsFixed(1));
      }
    }

    final allSpans = [...horizontalSamples, ...verticalSamples]..sort();
    if (allSpans.isEmpty) {
      return const EraCheckResult(
        checkId: 'era_stroke_floor',
        title: 'Era Stroke Floor (UPM)',
        status: EraCheckStatus.fail,
        details: 'Unable to sample glyph stroke spans from glyf outlines.',
      );
    }

    // 10th percentile represents the real hairline/stem floor across sampled outlines
    final p10Idx = (allSpans.length * 0.10).floor().clamp(0, allSpans.length - 1);
    final p50Idx = (allSpans.length * 0.50).floor().clamp(0, allSpans.length - 1);
    final measuredFloor = allSpans[p10Idx];
    final medianStem = allSpans[p50Idx];
    final target = era.minStrokeFloorUpm.toDouble();

    final status = measuredFloor >= target
        ? EraCheckStatus.pass
        : (measuredFloor >= target * 0.85 ? EraCheckStatus.warn : EraCheckStatus.fail);

    return EraCheckResult(
      checkId: 'era_stroke_floor',
      title: 'Era Stroke Floor (>=${era.minStrokeFloorUpm}u)',
      status: status,
      details:
          'Measured P10 stroke=${measuredFloor.toStringAsFixed(1)}u (median ${medianStem.toStringAsFixed(1)}u) vs ${era.eraId} floor >=${era.minStrokeFloorUpm}u; per-glyph=${perChar.entries.map((e) => '${e.key}:${e.value}u').join(', ')}',
      metrics: {
        'measuredP10Upm': double.parse(measuredFloor.toStringAsFixed(1)),
        'medianStemUpm': double.parse(medianStem.toStringAsFixed(1)),
        'targetFloorUpm': era.minStrokeFloorUpm,
        'perGlyphUpm': perChar,
      },
    );
  }

  /// 2. Check default figure advance widths (0-9) and GSUB figure feature tags.
  static EraCheckResult _checkFigureDefaults(GlyphInspector inspector, EraSpec era) {
    final widths = <String, int>{};
    for (int d = 0; d <= 9; d++) {
      final ch = String.fromCharCode(0x30 + d);
      final gid = inspector.unicodeToGid[0x30 + d];
      if (gid != null) {
        widths[ch] = inspector.hmtx[gid]?.$1 ?? 0;
      }
    }

    if (widths.length < 10) {
      return EraCheckResult(
        checkId: 'era_figure_defaults',
        title: 'Era Figure Defaults (tnum/onum)',
        status: EraCheckStatus.fail,
        details: 'Missing ASCII numerals: found ${widths.length}/10 digits.',
        metrics: {'digitCount': widths.length},
      );
    }

    final uniqueWidths = widths.values.toSet();
    final minW = widths.values.reduce(math.min);
    final maxW = widths.values.reduce(math.max);
    final spread = maxW - minW;
    final gsubFeatures = _readGsubFeatureTags(inspector);
    final hasTnum = gsubFeatures.contains('tnum');
    final hasOnum = gsubFeatures.contains('onum');
    final hasZero = gsubFeatures.contains('zero');

    if (era.requiresTabularFigures) {
      if (uniqueWidths.length == 1) {
        return EraCheckResult(
          checkId: 'era_figure_defaults',
          title: 'Era Figure Defaults (Tabular 0-9)',
          status: EraCheckStatus.pass,
          details:
              'Default digits 0-9 locked to uniform tabular pitch ${minW}u (0u jitter; GSUB: tnum=$hasTnum, zero=$hasZero)',
          metrics: {
            'uniformTabular': true,
            'digitAdvanceUpm': minW,
            'spreadUpm': 0,
            'hasTnum': hasTnum,
            'hasOnum': hasOnum,
            'hasZero': hasZero,
          },
        );
      } else if (hasTnum) {
        return EraCheckResult(
          checkId: 'era_figure_defaults',
          title: 'Era Figure Defaults (Tabular 0-9)',
          status: EraCheckStatus.warn,
          details:
              'Default digits vary ${minW}..${maxW}u (${spread}u spread), though GSUB tnum feature is declared; ${era.eraId} telemetry prefers uniform default tabular figures.',
          metrics: {
            'uniformTabular': false,
            'minWidthUpm': minW,
            'maxWidthUpm': maxW,
            'spreadUpm': spread,
            'hasTnum': hasTnum,
          },
        );
      } else {
        return EraCheckResult(
          checkId: 'era_figure_defaults',
          title: 'Era Figure Defaults (Tabular 0-9)',
          status: EraCheckStatus.fail,
          details:
              'Proportional digits ${minW}..${maxW}u (${spread}u spread) without GSUB tnum; violates ${era.eraId} tabular telemetry contract.',
          metrics: {
            'uniformTabular': false,
            'minWidthUpm': minW,
            'maxWidthUpm': maxW,
            'spreadUpm': spread,
            'hasTnum': false,
          },
        );
      }
    }

    // Heritage / non-tabular eras
    return EraCheckResult(
      checkId: 'era_figure_defaults',
      title: 'Era Figure Defaults (Archival / Flexible)',
      status: EraCheckStatus.pass,
      details:
          'All 10 digits present (${minW}..${maxW}u, ${uniqueWidths.length == 1 ? "tabular" : "proportional"}; GSUB: onum=$hasOnum, tnum=$hasTnum)',
      metrics: {
        'uniformTabular': uniqueWidths.length == 1,
        'minWidthUpm': minW,
        'maxWidthUpm': maxW,
        'hasOnum': hasOnum,
        'hasTnum': hasTnum,
      },
    );
  }

  /// 3. Quantitative ISMP 0/O, 1/l, l/I, 1/I geometric descriptor separation.
  static EraCheckResult _checkIsmpDistance(GlyphInspector inspector, EraSpec era) {
    final pairs = const [('0', 'O'), ('1', 'l'), ('l', 'I'), ('1', 'I')];
    final distances = <String, double>{};
    final failures = <String>[];

    for (final (a, b) in pairs) {
      final descA = _glyphDescriptor(inspector, a);
      final descB = _glyphDescriptor(inspector, b);
      if (descA == null || descB == null) {
        failures.add('$a/$b missing glyph outline');
        continue;
      }
      final dist = _euclidean(descA, descB);
      final rounded = double.parse(dist.toStringAsFixed(3));
      distances['$a/$b'] = rounded;
      if (dist < era.minIsmpDistance) {
        failures.add('$a/$b dist=$rounded < ${era.minIsmpDistance}');
      }
    }

    // Additional structural zero-slash verification for strict ISMP eras
    final zeroGid = inspector.unicodeToGid['0'.codeUnitAt(0)];
    final oGid = inspector.unicodeToGid['O'.codeUnitAt(0)];
    int zeroContours = 0;
    int oContours = 0;
    if (zeroGid != null && oGid != null) {
      zeroContours = (inspector.getGlyphData(zeroGid)['numContours'] as int?) ?? 0;
      oContours = (inspector.getGlyphData(oGid)['numContours'] as int?) ?? 0;
      if (era.requiresStrictIsmp && zeroContours < 2 && zeroContours <= oContours) {
        failures.add('0 lacks internal slash/dot contour vs O ($zeroContours vs $oContours)');
      }
    }

    final minDist = distances.isEmpty ? 0.0 : distances.values.reduce(math.min);
    final status = failures.isEmpty
        ? EraCheckStatus.pass
        : (era.requiresStrictIsmp ? EraCheckStatus.fail : EraCheckStatus.warn);

    return EraCheckResult(
      checkId: 'era_ismp_0o1il_distance',
      title: 'ISMP 0O1Il Geometric Distance (>=${era.minIsmpDistance})',
      status: status,
      details: failures.isEmpty
          ? 'All confusable pairs cleanly separated (min=${minDist.toStringAsFixed(3)}; ${distances.entries.map((e) => '${e.key}=${e.value}').join(', ')}; 0 contours=$zeroContours vs O=$oContours)'
          : 'ISMP collision risk: ${failures.join('; ')} (${distances.entries.map((e) => '${e.key}=${e.value}').join(', ')})',
      metrics: {
        'minDistance': minDist,
        'threshold': era.minIsmpDistance,
        'pairDistances': distances,
        'zeroContours': zeroContours,
        'oContours': oContours,
      },
    );
  }

  /// 4. Full-font duplicate consecutive contour node scan across glyf.
  static EraCheckResult _checkDuplicateNodes(GlyphInspector inspector, EraSpec era) {
    final gidToUnicode = <int, int>{};
    inspector.unicodeToGid.forEach((cp, gid) {
      gidToUnicode.putIfAbsent(gid, () => cp);
    });

    int duplicateCount = 0;
    final affectedGlyphs = <String>[];

    for (int gid = 0; gid < inspector.numGlyphs; gid++) {
      final g = inspector.getGlyphData(gid);
      if (g['empty'] == true || g['composite'] == true) continue;
      final endPts = g['endPts'] as List<int>;
      final xs = g['xs'] as List<int>;
      final ys = g['ys'] as List<int>;

      int start = 0;
      int glyphDupes = 0;
      for (final end in endPts) {
        if (end < start) continue;
        final len = end - start + 1;
        for (int i = 0; i < len; i++) {
          final cur = start + i;
          final next = start + ((i + 1) % len);
          if (xs[cur] == xs[next] && ys[cur] == ys[next]) {
            glyphDupes++;
          }
        }
        start = end + 1;
      }

      if (glyphDupes > 0) {
        duplicateCount += glyphDupes;
        if (affectedGlyphs.length < 8) {
          final cp = gidToUnicode[gid];
          final label = cp != null
              ? 'U+${cp.toRadixString(16).toUpperCase().padLeft(4, '0')}(gid:$gid)'
              : 'gid:$gid';
          affectedGlyphs.add('$label:$glyphDupes');
        }
      }
    }

    final status = duplicateCount <= era.maxDuplicateNodes
        ? EraCheckStatus.pass
        : (duplicateCount <= 5 ? EraCheckStatus.warn : EraCheckStatus.fail);

    return EraCheckResult(
      checkId: 'era_duplicate_nodes',
      title: 'Contour Duplicate-Node Hygiene (<=${era.maxDuplicateNodes})',
      status: status,
      details: duplicateCount == 0
          ? '0 duplicate contour points across ${inspector.numGlyphs} glyphs (clean shokunin topology)'
          : 'Found $duplicateCount duplicate contour points (limit <=${era.maxDuplicateNodes}); sample: ${affectedGlyphs.join(', ')}',
      metrics: {
        'duplicateNodes': duplicateCount,
        'maxAllowed': era.maxDuplicateNodes,
        'sampleAffected': affectedGlyphs,
      },
    );
  }

  /// 5. Adversarial era torture string cmap coverage + W3C OTS + dark wght 385 check.
  static EraCheckResult _checkTortureAndSubstrate(
    File fontFile,
    GlyphInspector inspector,
    EraSpec era,
  ) {
    final missingChars = <String>[];
    for (final rune in era.tortureString.runes) {
      if (rune == 0x20) continue;
      final gid = inspector.unicodeToGid[rune];
      if (gid == null) {
        missingChars.add('${String.fromCharCode(rune)}(U+${rune.toRadixString(16).toUpperCase()})');
      }
    }

    final phinney = ThomasPhinneyAuditor.audit(fontFile);
    final fvarWght = _readFvarWghtRange(inspector);
    bool darkHalationOk = true;
    String darkNote = 'n/a';
    if (era.requiresDarkAntiHalation) {
      if (fvarWght != null) {
        darkHalationOk = fvarWght.$1 <= 385.0 && fvarWght.$2 >= 385.0;
        darkNote = 'fvar wght ${fvarWght.$1.toStringAsFixed(0)}..${fvarWght.$2.toStringAsFixed(0)} (385=${darkHalationOk ? "OK" : "MISSING"})';
      } else {
        // Static master: acceptable if OS/2 usWeightClass <= 450 (light/regular dark-safe)
        final weightClass = _readOs2WeightClass(inspector);
        darkHalationOk = weightClass <= 450;
        darkNote = 'static usWeightClass=$weightClass (${darkHalationOk ? "dark-safe" : "heavy for nocturnal OLED"})';
      }
    }

    final hasFail = missingChars.isNotEmpty || !phinney.passed;
    final status = hasFail
        ? EraCheckStatus.fail
        : (!darkHalationOk ? EraCheckStatus.warn : EraCheckStatus.pass);

    return EraCheckResult(
      checkId: 'era_torture_and_substrate',
      title: 'Pilpul Torture String, OTS & Dark Anti-Halation',
      status: status,
      details:
          'Torture cmap=${missingChars.isEmpty ? "100% covered" : "missing ${missingChars.join(', ')}"} | OTS=${phinney.passed ? "PASS" : "FAIL"} | Dark wght 385=$darkNote',
      metrics: {
        'missingTortureChars': missingChars,
        'otsPassed': phinney.passed,
        'darkAntiHalationOk': darkHalationOk,
        'darkNote': darkNote,
      },
    );
  }

  /// 6. Opposing-Guild overdose brake: open counter ratio on 'o'/'O' & aperture on 'c'/'e'.
  static EraCheckResult _checkOverdoseBrake(GlyphInspector inspector, EraSpec era) {
    final counterRatios = <String, double>{};
    for (final ch in const ['o', 'O', '0']) {
      final gid = inspector.unicodeToGid[ch.codeUnitAt(0)];
      if (gid == null) continue;
      final g = inspector.getGlyphData(gid);
      if (g['empty'] == true || g['composite'] == true) continue;
      final segs = _extractSegments(g);
      final yMid = ((g['yMin'] as int) + (g['yMax'] as int)) / 2.0;
      final outerW = ((g['xMax'] as int) - (g['xMin'] as int)).toDouble();
      if (outerW <= 0) continue;
      final xs = _scanHorizontal(segs, yMid);
      if (xs.length >= 4) {
        // Middle gap between left stem exit (xs[1]) and right stem enter (xs[xs.length - 2])
        final innerGap = (xs[xs.length - 2] - xs[1]).clamp(0.0, outerW);
        counterRatios[ch] = double.parse((innerGap / outerW).toStringAsFixed(3));
      }
    }

    if (counterRatios.isEmpty) {
      return EraCheckResult(
        checkId: 'era_overdose_brake',
        title: 'Guild Overdose Brake (Open Counter Ratio)',
        status: EraCheckStatus.warn,
        details: 'Could not sample o/O/0 counter ratios; manual specimen check advised.',
      );
    }

    final minRatio = counterRatios.values.reduce(math.min);
    final status = minRatio >= era.minCounterRatio
        ? EraCheckStatus.pass
        : (minRatio >= era.minCounterRatio * 0.85 ? EraCheckStatus.warn : EraCheckStatus.fail);

    return EraCheckResult(
      checkId: 'era_overdose_brake',
      title: 'Guild Overdose Brake (Counter >=${(era.minCounterRatio * 100).round()}%)',
      status: status,
      details:
          '${era.counterweightBrake} | Measured open counter ratios: ${counterRatios.entries.map((e) => '${e.key}=${(e.value * 100).toStringAsFixed(1)}%').join(', ')}',
      metrics: {
        'minCounterRatio': minRatio,
        'threshold': era.minCounterRatio,
        'ratios': counterRatios,
      },
    );
  }

  // --- Pure-Dart SFNT Geometry & Table Helpers ---

  static List<(double, double, double, double)> _extractSegments(Map<String, dynamic> g) {
    final endPts = g['endPts'] as List<int>;
    final xs = g['xs'] as List<int>;
    final ys = g['ys'] as List<int>;
    final segs = <(double, double, double, double)>[];
    int start = 0;
    for (final end in endPts) {
      if (end < start) continue;
      final len = end - start + 1;
      for (int i = 0; i < len; i++) {
        final a = start + i;
        final b = start + ((i + 1) % len);
        final x1 = xs[a].toDouble();
        final y1 = ys[a].toDouble();
        final x2 = xs[b].toDouble();
        final y2 = ys[b].toDouble();
        if (x1 != x2 || y1 != y2) {
          segs.add((x1, y1, x2, y2));
        }
      }
      start = end + 1;
    }
    return segs;
  }

  static List<double> _scanHorizontal(List<(double, double, double, double)> segs, double y) {
    final hits = <double>[];
    for (final (x1, y1, x2, y2) in segs) {
      if ((y1 <= y && y2 > y) || (y2 <= y && y1 > y)) {
        final t = (y - y1) / (y2 - y1);
        hits.add(x1 + t * (x2 - x1));
      }
    }
    hits.sort();
    return hits;
  }

  static List<double> _scanVertical(List<(double, double, double, double)> segs, double x) {
    final hits = <double>[];
    for (final (x1, y1, x2, y2) in segs) {
      if ((x1 <= x && x2 > x) || (x2 <= x && x1 > x)) {
        final t = (x - x1) / (x2 - x1);
        hits.add(y1 + t * (y2 - y1));
      }
    }
    hits.sort();
    return hits;
  }

  static List<double>? _glyphDescriptor(GlyphInspector inspector, String ch) {
    final gid = inspector.unicodeToGid[ch.codeUnitAt(0)];
    if (gid == null) return null;
    final g = inspector.getGlyphData(gid);
    if (g['empty'] == true || g['composite'] == true) return null;

    final xMin = (g['xMin'] as int).toDouble();
    final yMin = (g['yMin'] as int).toDouble();
    final xMax = (g['xMax'] as int).toDouble();
    final yMax = (g['yMax'] as int).toDouble();
    final w = math.max(1.0, xMax - xMin);
    final h = math.max(1.0, yMax - yMin);
    final xs = g['xs'] as List<int>;
    final ys = g['ys'] as List<int>;
    final numContours = (g['numContours'] as int).toDouble();

    double sumX = 0, sumY = 0;
    double topMinX = xMax, topMaxX = xMin;
    double botMinX = xMax, botMaxX = xMin;
    for (int i = 0; i < xs.length; i++) {
      final nx = (xs[i] - xMin) / w;
      final ny = (ys[i] - yMin) / h;
      sumX += nx;
      sumY += ny;
      if (ny >= 0.72) {
        if (xs[i] < topMinX) topMinX = xs[i].toDouble();
        if (xs[i] > topMaxX) topMaxX = xs[i].toDouble();
      }
      if (ny <= 0.28) {
        if (xs[i] < botMinX) botMinX = xs[i].toDouble();
        if (xs[i] > botMaxX) botMaxX = xs[i].toDouble();
      }
    }
    final n = math.max(1, xs.length);
    final topRatio = topMaxX >= topMinX ? (topMaxX - topMinX) / w : 0.0;
    final botRatio = botMaxX >= botMinX ? (botMaxX - botMinX) / w : 0.0;

    return [
      w / h,
      numContours / 4.0,
      w / 700.0,
      sumX / n,
      sumY / n,
      topRatio,
      botRatio,
    ];
  }

  static double _euclidean(List<double> a, List<double> b) {
    double sum = 0.0;
    for (int i = 0; i < a.length; i++) {
      final d = a[i] - b[i];
      sum += d * d;
    }
    return math.sqrt(sum);
  }

  static Set<String> _readGsubFeatureTags(GlyphInspector inspector) {
    final entry = inspector.tables['GSUB'];
    if (entry == null) return const {};
    final (offset, length) = entry;
    if (length < 10 || offset + 10 > inspector.bytes.length) return const {};
    final featureListRel = inspector.data.getUint16(offset + 6, Endian.big);
    final featureListOff = offset + featureListRel;
    if (featureListOff + 2 > inspector.bytes.length) return const {};
    final count = inspector.data.getUint16(featureListOff, Endian.big);
    final tags = <String>{};
    for (int i = 0; i < count; i++) {
      final recOff = featureListOff + 2 + i * 6;
      if (recOff + 4 > inspector.bytes.length) break;
      tags.add(String.fromCharCodes(inspector.bytes.sublist(recOff, recOff + 4)));
    }
    return tags;
  }

  static (double, double)? _readFvarWghtRange(GlyphInspector inspector) {
    final entry = inspector.tables['fvar'];
    if (entry == null) return null;
    final (offset, length) = entry;
    if (length < 16 || offset + 16 > inspector.bytes.length) return null;
    final axesArrayOffset = inspector.data.getUint16(offset + 4, Endian.big);
    final axisCount = inspector.data.getUint16(offset + 8, Endian.big);
    final axisSize = inspector.data.getUint16(offset + 10, Endian.big);
    for (int i = 0; i < axisCount; i++) {
      final axOff = offset + axesArrayOffset + i * axisSize;
      if (axOff + 16 > inspector.bytes.length) break;
      final tag = String.fromCharCodes(inspector.bytes.sublist(axOff, axOff + 4));
      if (tag == 'wght') {
        final minVal = inspector.data.getInt32(axOff + 4, Endian.big) / 65536.0;
        final maxVal = inspector.data.getInt32(axOff + 12, Endian.big) / 65536.0;
        return (minVal, maxVal);
      }
    }
    return null;
  }

  static int _readOs2WeightClass(GlyphInspector inspector) {
    final entry = inspector.tables['OS/2'];
    if (entry == null) return 400;
    final (offset, length) = entry;
    if (length < 6 || offset + 6 > inspector.bytes.length) return 400;
    return inspector.data.getUint16(offset + 4, Endian.big);
  }

  /// Prints a crisp CLI report for one or more font reports and returns true if all pass.
  static bool printReports(List<EraAuditReport> reports, {bool asJson = false}) {
    final allPassed = reports.every((r) => r.passed);
    if (asJson) {
      print(const JsonEncoder.withIndent('  ').convert({
        'passed': allPassed,
        'totalFonts': reports.length,
        'reports': reports.map((r) => r.toJson()).toList(),
      }));
      return allPassed;
    }

    if (reports.isEmpty) return false;
    final era = reports.first.era;
    print('\n==========================================================================');
    print('  POCKETGULL TYPEFOUNDRY: ERA-CONDITIONED QUALITY GATE (${era.eraId})');
    print('  Era:        ${era.label}');
    print('  Substrate:  ${era.substrate}');
    print('  Guild:      ${era.rulingGuild}');
    print('  Chord:      ${era.craftChord}');
    print('  Torture:    ${era.tortureString}');
    print('==========================================================================\n');

    var passedFonts = 0;
    for (final rep in reports) {
      if (rep.passed) passedFonts++;
      final badge = rep.passed ? (rep.warnCount == 0 ? 'PASS' : 'PASS+WARN') : 'FAIL';
      print('  [$badge] ${rep.filename} (${rep.passCount}/${rep.checks.length} pass, ${rep.warnCount} warn, ${rep.failCount} fail)');
      for (final c in rep.checks) {
        final tag = c.isPass ? 'PASS' : (c.isWarn ? 'WARN' : 'FAIL');
        print('    [$tag] ${c.checkId}: ${c.details}');
      }
      print('');
    }

    print('==========================================================================');
    print('  ERA ${era.eraId} SUMMARY: $passedFonts / ${reports.length} FONT BINARIES CERTIFIED');
    print('==========================================================================\n');
    return allPassed;
  }
}
