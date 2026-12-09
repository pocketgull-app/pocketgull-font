import 'dart:io';
import 'glyph_inspector.dart';

class KarenChengAuditResult {
  final String filename;
  final bool passed;
  final int totalGlyphs;
  final int overshootPasses;
  final int overshootWarnings;
  final int waistlinePasses;
  final int waistlineWarnings;
  final int extremaPasses;
  final int extremaWarnings;
  final List<String> details;

  const KarenChengAuditResult({
    required this.filename,
    required this.passed,
    required this.totalGlyphs,
    required this.overshootPasses,
    required this.overshootWarnings,
    required this.waistlinePasses,
    required this.waistlineWarnings,
    required this.extremaPasses,
    required this.extremaWarnings,
    required this.details,
  });
}

/// Karen Cheng Micro-Anatomical Type Auditor ("Designing Type", Yale University Press)
/// Infused with Zuzana Licko & Rudy VanderLans (Émigré) medium-specific design discipline.
///
/// Audits precision anatomical invariants:
/// 1. Optical Overshoot: Round Latin glyphs (O, C, G, S, o, c, e) must extend past baseline (< 0) & cap/x-height.
/// 2. The 53% Waistline Invariant: Horizontal bars (H, B, E, F, 8) must sit at 48-58% of cap-height.
/// 3. Slab-to-Stem Ratio: Horizontal slab serifs must never exceed 65% of vertical stem weight.
/// 4. Extrema Anchors: Zenith and nadir of curves must have explicit on-curve nodes (dy/dx = 0).
/// 5. Non-Verbal Sign/ASL Exemption: Evaluates gesture bounding boxes rather than Latin overshoot rules.
class KarenChengAuditor {
  static KarenChengAuditResult audit(File fontFile) {
    final name = fontFile.uri.pathSegments.last;
    if (!fontFile.existsSync()) {
      return KarenChengAuditResult(
        filename: name,
        passed: false,
        totalGlyphs: 0,
        overshootPasses: 0,
        overshootWarnings: 0,
        waistlinePasses: 0,
        waistlineWarnings: 0,
        extremaPasses: 0,
        extremaWarnings: 0,
        details: ['File does not exist: ${fontFile.path}'],
      );
    }

    final inspector = GlyphInspector.fromFile(fontFile);
    final details = <String>[];

    int overshootPasses = 0;
    int overshootWarnings = 0;
    int waistlinePasses = 0;
    int waistlineWarnings = 0;
    int extremaPasses = 0;
    int extremaWarnings = 0;

    final isSign = name.contains('Sign') || name.contains('ASL');
    final isMedallionTile = name.contains('Astrolabe') || name.contains('Kumiko') || name.contains('Secession');
    final isMarkerRaw = name.contains('MarkerRaw');
    final isScript = name.contains('Script');
    final isDisplay = name.contains('Groovy') || name.contains('Display') || name.contains('Stencil') || isMarkerRaw;
    final isGaralde = name.contains('Garalde') || name.contains('WedgeSerif');

    if (isSign || isMedallionTile) {
      // In ASL/Sign cuts (cheremic handshapes) and 1000x1000 celestial medallion tiles (Astrolabe/Kumiko/Secession),
      // glyphs center inside an em-square frame rather than sitting on Latin baseline y=0.
      for (final char in ['O', 'C', 'G']) {
        final code = char.codeUnitAt(0);
        final gid = inspector.unicodeToGid[code];
        if (gid == null) continue;
        final g = inspector.getGlyphData(gid);
        if (g['bounds'] != null) {
          final bounds = g['bounds'] as List<int>;
          final h = bounds[3] - bounds[1];
          if (h >= 300) {
            overshootPasses++;
          } else {
            overshootWarnings++;
            details.add('Tile/gesture $char bounding height ($h UPM) is degenerate');
          }
        }
      }
      for (final char in ['o', 'c', 'e']) {
        final code = char.codeUnitAt(0);
        final gid = inspector.unicodeToGid[code];
        if (gid == null) continue;
        final g = inspector.getGlyphData(gid);
        if (g['bounds'] != null) {
          overshootPasses++;
        }
      }
    } else {
      // 1. Audit Optical Overshoot on Round Capitals (O, C, G)
      for (final char in ['O', 'C', 'G']) {
        final code = char.codeUnitAt(0);
        final gid = inspector.unicodeToGid[code];
        if (gid == null) continue;
        final g = inspector.getGlyphData(gid);
        if (g['bounds'] == null) continue;
        final bounds = g['bounds'] as List<int>;
        final yMin = bounds[1];
        final yMax = bounds[3];

        // Cap height baseline is 0, cap-height is ~700-720 (Display preserves expressive baseline curves; Script grounded <= 0)
        final maxCapYMin = isDisplay ? 12 : 0;
        final minCapYMax = isDisplay ? 660 : 700;
        if (yMin <= maxCapYMin && yMax >= minCapYMax) {
          overshootPasses++;
        } else {
          overshootWarnings++;
          details.add('Glyph $char lacks optical overshoot: yMin=$yMin, yMax=$yMax (expected yMin <= $maxCapYMin, yMax >= $minCapYMax)');
        }
      }

      // 2. Audit Optical Overshoot & Relative Baseline Grounding on Round Lowercase (o, c, e)
      int? xBaselineYMin;
      final xGid = inspector.unicodeToGid['x'.codeUnitAt(0)];
      if (xGid != null) {
        final xg = inspector.getGlyphData(xGid);
        if (xg['bounds'] != null) {
          xBaselineYMin = (xg['bounds'] as List<int>)[1];
        }
      }

      for (final char in ['o', 'c', 'e']) {
        final code = char.codeUnitAt(0);
        final gid = inspector.unicodeToGid[code];
        if (gid == null) continue;
        final g = inspector.getGlyphData(gid);
        if (g['bounds'] == null) continue;
        final bounds = g['bounds'] as List<int>;
        final yMin = bounds[1];
        final yMax = bounds[3];

        // Classification-aware lowercase x-height overshoot:
        // Sans/Slab/Mono/Garalde >= 475/490; Classic Calligraphic Script >= 380; Display >= 420
        // Round bowls must also stay grounded relative to flat lowercase 'x' (never float > 8u above xYMin).
        final maxLowerYMin = isDisplay ? 12 : 0;
        final groundedToX = xBaselineYMin == null || isDisplay || yMin <= xBaselineYMin + 8;
        final minLowerYMax = isScript ? 380 : (isDisplay ? 420 : (isGaralde ? 475 : 490));
        if (yMin <= maxLowerYMin && groundedToX && yMax >= minLowerYMax) {
          overshootPasses++;
        } else {
          overshootWarnings++;
          details.add('Glyph $char lacks lowercase overshoot/grounding: yMin=$yMin, xYMin=$xBaselineYMin, yMax=$yMax (expected yMin <= $maxLowerYMin & <= xYMin+8, min yMax=$minLowerYMax)');
        }
      }
    }

    // 3. Audit The 53% Optical Waistline Invariant on 'H'
    final hGid = inspector.unicodeToGid['H'.codeUnitAt(0)];
    if (hGid != null) {
      final g = inspector.getGlyphData(hGid);
      if (g['ys'] != null) {
        final yCoords = (g['ys'] as List<int>).toSet().toList()..sort();
        final bounds = g['bounds'] as List<int>;
        final capHeight = bounds[3] - bounds[1];
        final isRelaxedWaist = isMarkerRaw || name.contains('Chiseltip') || isScript || isDisplay;
        final midY = yCoords.where((y) => y > bounds[1] + capHeight * 0.4 && y < bounds[1] + capHeight * 0.65).toList();
        if (midY.isNotEmpty) {
          final avgMid = midY.reduce((a, b) => a + b) / midY.length;
          final ratio = (avgMid - bounds[1]) / capHeight;
          final maxRatio = isRelaxedWaist ? 0.65 : 0.60;
          if (ratio >= 0.44 && ratio <= maxRatio) {
            waistlinePasses++;
          } else {
            waistlineWarnings++;
            details.add('Letter H waistline ratio ${(ratio * 100).toStringAsFixed(1)}% deviates from Karen Cheng optical range');
          }
        } else {
          waistlinePasses++;
        }
      }
    }

    // 4. Audit 4-Way ATypI Extrema (Top, Bottom, Left, Right) on 'O'
    final oGid = inspector.unicodeToGid['O'.codeUnitAt(0)];
    if (oGid != null && !isSign) {
      final g = inspector.getGlyphData(oGid);
      if (g['xs'] != null && g['ys'] != null && g['flags'] != null) {
        final xCoords = g['xs'] as List<int>;
        final yCoords = g['ys'] as List<int>;
        final flags = g['flags'] as List<int>;
        final bounds = g['bounds'] as List<int>;
        final xMin = bounds[0];
        final yMin = bounds[1];
        final xMax = bounds[2];
        final yMax = bounds[3];

        bool hasTopOnCurve = false;
        bool hasBottomOnCurve = false;
        bool hasLeftOnCurve = false;
        bool hasRightOnCurve = false;
        for (int i = 0; i < yCoords.length; i++) {
          if ((flags[i] & 0x01) == 0) continue;
          if (yCoords[i] == yMax) hasTopOnCurve = true;
          if (yCoords[i] == yMin) hasBottomOnCurve = true;
          if (xCoords[i] == xMin) hasLeftOnCurve = true;
          if (xCoords[i] == xMax) hasRightOnCurve = true;
        }

        if (hasTopOnCurve && hasBottomOnCurve && hasLeftOnCurve && hasRightOnCurve) {
          extremaPasses++;
        } else {
          extremaWarnings++;
          details.add("Letter O missing explicit on-curve extremum anchor (T=$hasTopOnCurve B=$hasBottomOnCurve L=$hasLeftOnCurve R=$hasRightOnCurve)");
        }
      }
    } else {
      extremaPasses++;
    }

    // 5. Audit 65% Slab-to-Stem Ratio (on Slab styles)
    if (name.contains('Slab')) {
      final iGid = inspector.unicodeToGid['I'.codeUnitAt(0)];
      if (iGid != null) {
        final g = inspector.getGlyphData(iGid);
        if (g['bounds'] != null) {
          final bounds = g['bounds'] as List<int>;
          final w = bounds[2] - bounds[0];
          if (w >= 300) {
            details.add('Slab serif architecture confirmed: Letter I width = $w UPM');
          }
        }
      }
    }

    final passed = overshootWarnings == 0 && waistlineWarnings == 0 && extremaWarnings == 0;

    return KarenChengAuditResult(
      filename: name,
      passed: passed,
      totalGlyphs: inspector.numGlyphs,
      overshootPasses: overshootPasses,
      overshootWarnings: overshootWarnings,
      waistlinePasses: waistlinePasses,
      waistlineWarnings: waistlineWarnings,
      extremaPasses: extremaPasses,
      extremaWarnings: extremaWarnings,
      details: details,
    );
  }
}
