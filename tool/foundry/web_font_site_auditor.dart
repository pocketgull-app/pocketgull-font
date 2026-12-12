// SPDX-License-Identifier: Apache-2.0
// Copyright (c) 2026 PocketGull LLC & Phillip Gear (GearArts Foundry)
//
// Pure Dart 3.11 Live HTTP + Binary SFNT/WOFF2 Font Quality Gate.
// Crawls a live local or production web origin (e.g. http://127.0.0.1:4324/),
// discovers all @font-face declarations across pages/CSS, validates live HTTP
// delivery + Observatory 125+ headers + WOFF2 wire integrity, resolves each
// font to its authoritative TTF master, and runs ALL 5 Dart Foundry auditors
// (FoundrySpector, ThomasPhinney, KarenCheng, EllenLupton, VarSpector) plus
// Rule 7 OpenType version/cmap provenance checks.

import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'ellen_lupton_auditor.dart';
import 'foundry_spector.dart';
import 'karen_cheng_auditor.dart';
import 'phinney_auditor.dart';
import 'var_spector.dart';

class FontFaceDeclaration {
  final String cssUrl;
  final String family;
  final String fontUrl;
  final String weight;
  final String fontDisplay;

  const FontFaceDeclaration({
    required this.cssUrl,
    required this.family,
    required this.fontUrl,
    required this.weight,
    required this.fontDisplay,
  });
}

class FontProvenanceInfo {
  final String versionString;
  final double? versionNumber;
  final bool hasLegacyMetadata;
  final bool hasFvar;
  final int cmapCodepoints;
  final int numTables;
  final int unitsPerEm;
  final int capHeight;
  final int xHeight;
  final int typoAscender;
  final int typoDescender;
  final bool hheaTypoSynced;

  const FontProvenanceInfo({
    required this.versionString,
    required this.versionNumber,
    required this.hasLegacyMetadata,
    required this.hasFvar,
    required this.cmapCodepoints,
    required this.numTables,
    required this.unitsPerEm,
    required this.capHeight,
    required this.xHeight,
    required this.typoAscender,
    required this.typoDescender,
    required this.hheaTypoSynced,
  });
}

class AuditedWebFontResult {
  final String fontFileName;
  final String url;
  final List<String> declaredFamilies;
  final List<String> fontDisplays;
  final int httpStatus;
  final String contentType;
  final String corpHeader;
  final int woff2Bytes;
  final bool woff2MagicValid;
  final int woff2SfntTotalSize;
  final String? masterTtfPath;
  final FontProvenanceInfo? provenance;
  final bool spectorPassed;
  final int spectorPass;
  final int spectorTotal;
  final int spectorWarn;
  final int spectorFail;
  final List<String> spectorIssues;
  final bool? varSpectorPassed;
  final int varSpectorPass;
  final int varSpectorTotal;
  final int varSpectorWarn;
  final int varSpectorFail;
  final List<String> varSpectorIssues;
  final bool phinneyPassed;
  final String phinneyMessage;
  final bool chengPassed;
  final bool luptonPassed;
  final List<String> gateViolations;

  const AuditedWebFontResult({
    required this.fontFileName,
    required this.url,
    required this.declaredFamilies,
    required this.fontDisplays,
    required this.httpStatus,
    required this.contentType,
    required this.corpHeader,
    required this.woff2Bytes,
    required this.woff2MagicValid,
    required this.woff2SfntTotalSize,
    required this.masterTtfPath,
    required this.provenance,
    required this.spectorPassed,
    required this.spectorPass,
    required this.spectorTotal,
    required this.spectorWarn,
    required this.spectorFail,
    required this.spectorIssues,
    required this.varSpectorPassed,
    required this.varSpectorPass,
    required this.varSpectorTotal,
    required this.varSpectorWarn,
    required this.varSpectorFail,
    required this.varSpectorIssues,
    required this.phinneyPassed,
    required this.phinneyMessage,
    required this.chengPassed,
    required this.luptonPassed,
    required this.gateViolations,
  });

  bool get passed => gateViolations.isEmpty;

  Map<String, dynamic> toJson() => {
        'fontFileName': fontFileName,
        'url': url,
        'declaredFamilies': declaredFamilies,
        'fontDisplays': fontDisplays,
        'passed': passed,
        'http': {
          'status': httpStatus,
          'contentType': contentType,
          'corp': corpHeader,
          'woff2Bytes': woff2Bytes,
          'woff2MagicValid': woff2MagicValid,
          'woff2SfntTotalSize': woff2SfntTotalSize,
          'compressionPct': woff2SfntTotalSize > 0
              ? double.parse(((1.0 - (woff2Bytes / woff2SfntTotalSize)) * 100.0).toStringAsFixed(1))
              : null,
        },
        'masterTtfPath': masterTtfPath,
        'provenance': provenance == null
            ? null
            : {
                'versionString': provenance!.versionString,
                'versionNumber': provenance!.versionNumber,
                'hasLegacyMetadata': provenance!.hasLegacyMetadata,
                'isVariable': provenance!.hasFvar,
                'cmapCodepoints': provenance!.cmapCodepoints,
                'numTables': provenance!.numTables,
                'unitsPerEm': provenance!.unitsPerEm,
                'capHeight': provenance!.capHeight,
                'xHeight': provenance!.xHeight,
                'typoAscender': provenance!.typoAscender,
                'typoDescender': provenance!.typoDescender,
              },
        'auditors': {
          'foundrySpector': {
            'passed': spectorPassed,
            'pass': spectorPass,
            'total': spectorTotal,
            'warn': spectorWarn,
            'fail': spectorFail,
            'issues': spectorIssues,
          },
          'varSpector': varSpectorPassed == null
              ? null
              : {
                  'passed': varSpectorPassed,
                  'pass': varSpectorPass,
                  'total': varSpectorTotal,
                  'warn': varSpectorWarn,
                  'fail': varSpectorFail,
                  'issues': varSpectorIssues,
                },
          'thomasPhinney': {
            'passed': phinneyPassed,
            'message': phinneyMessage,
          },
          'karenCheng': {'passed': chengPassed},
          'ellenLupton': {'passed': luptonPassed},
        },
        'gateViolations': gateViolations,
      };
}

class WebFontSiteAuditor {
  static Future<bool> auditSite({
    required String baseUrl,
    required String typefaceRoot,
    List<String> extraPages = const ['/', '/almanac.html'],
    String? localPublicFontsDir,
    String? jsonOutPath,
  }) async {
    final normalizedBase = baseUrl.endsWith('/') ? baseUrl.substring(0, baseUrl.length - 1) : baseUrl;
    final client = HttpClient()
      ..connectionTimeout = const Duration(seconds: 6)
      ..findProxy = (uri) {
        if (uri.host == '127.0.0.1' || uri.host == 'localhost' || uri.host == '::1') {
          return 'DIRECT';
        }
        return HttpClient.findProxyFromEnvironment(uri);
      };

    print('\n============================================================================');
    print('  POCKETGULL x GEARARTS: LIVE WEB FONT QUALITY GATE (DART 3.11)');
    print('  Target Origin: $normalizedBase');
    print('============================================================================\n');

    final pageIssues = <String>[];
    final discoveredCssUrls = <String>{};
    final htmlChecked = <String>[];

    try {
      // 1. Fetch HTML entry pages & verify Observatory 125+ font-delivery headers
      for (final page in extraPages) {
        final uri = Uri.parse('$normalizedBase$page');
        final resp = await _fetchBytes(client, uri);
        if (resp == null || resp.statusCode != 200) {
          pageIssues.add('HTTP ${resp?.statusCode ?? "ERR"} fetching $uri');
          print('  [FAIL] GET $uri -> ${resp?.statusCode ?? "CONNECTION FAILED"}');
          continue;
        }
        htmlChecked.add(uri.toString());
        final csp = resp.headers['content-security-policy'] ?? '';
        final corp = resp.headers['cross-origin-resource-policy'] ?? '';
        final coop = resp.headers['cross-origin-opener-policy'] ?? '';
        final coep = resp.headers['cross-origin-embedder-policy'] ?? '';
        final nosniff = resp.headers['x-content-type-options'] ?? '';
        final hsts = resp.headers['strict-transport-security'] ?? '';
        final hasFontSrc = csp.contains("font-src 'self'");
        final scriptSrcMatch = RegExp(r'script-src\s+([^;]+)').firstMatch(csp)?.group(1) ?? '';
        final scriptSafe = scriptSrcMatch.isNotEmpty && !scriptSrcMatch.contains("'unsafe-inline'");
        final coopOk = coop == 'same-origin';
        final coepOk = coep == 'credentialless' || coep == 'require-corp';
        final corpOk = corp == 'same-origin';
        final nosniffOk = nosniff == 'nosniff';
        final hstsOk = hsts.contains('max-age=31536000');
        final headersOk = hasFontSrc && scriptSafe && coopOk && coepOk && corpOk && nosniffOk && hstsOk;
        print('  [${headersOk ? "PASS" : "FAIL"}] GET $uri (${resp.bytes.length} B) | CSP(font/script)=${hasFontSrc && scriptSafe ? "OK" : "FAIL"} | HSTS=$hstsOk | COOP=$coopOk | COEP=$coepOk | CORP=$corpOk | nosniff=$nosniffOk');
        if (!hasFontSrc) pageIssues.add('$uri missing font-src \'self\' in CSP');
        if (!scriptSafe) pageIssues.add('$uri script-src missing or contains unsafe-inline');
        if (!hstsOk) pageIssues.add('$uri missing HSTS max-age=31536000');
        if (!coopOk) pageIssues.add('$uri missing Cross-Origin-Opener-Policy: same-origin');
        if (!coepOk) pageIssues.add('$uri missing Cross-Origin-Embedder-Policy');
        if (!corpOk) pageIssues.add('$uri missing Cross-Origin-Resource-Policy: same-origin');
        if (!nosniffOk) pageIssues.add('$uri missing X-Content-Type-Options: nosniff');

        final html = utf8.decode(resp.bytes, allowMalformed: true);
        final linkRe = RegExp(r'<link[^>]+rel="stylesheet"[^>]+href="([^"]+)"', caseSensitive: false);
        for (final m in linkRe.allMatches(html)) {
          final href = m.group(1)!;
          final cssUri = uri.resolve(href);
          discoveredCssUrls.add(cssUri.toString());
        }
      }

      // 2. Crawl discovered CSS stylesheets (recursively following @import url(...))
      final declarations = <FontFaceDeclaration>[];
      final cssQueue = discoveredCssUrls.toList();
      final visitedCss = <String>{};
      while (cssQueue.isNotEmpty) {
        final cssUrl = cssQueue.removeAt(0);
        if (!visitedCss.add(cssUrl)) continue;
        discoveredCssUrls.add(cssUrl);
        final uri = Uri.parse(cssUrl);
        final resp = await _fetchBytes(client, uri);
        if (resp == null || resp.statusCode != 200) {
          pageIssues.add('Failed to fetch CSS $cssUrl');
          print('  [FAIL] CSS $cssUrl');
          continue;
        }
        final css = utf8.decode(resp.bytes, allowMalformed: true);
        final importRe = RegExp(r"@import\s+(?:url\(\s*)?['\x22]?([^'\x22);\s]+)['\x22]?\s*\)?\s*;", caseSensitive: false);
        var importCount = 0;
        for (final im in importRe.allMatches(css)) {
          final impUri = uri.resolve(im.group(1)!).toString();
          if (!visitedCss.contains(impUri)) {
            cssQueue.add(impUri);
            importCount++;
          }
        }
        final blockRe = RegExp(r'@font-face\s*\{([^}]+)\}', multiLine: true, dotAll: true);
        var countInFile = 0;
        for (final m in blockRe.allMatches(css)) {
          final body = m.group(1)!;
          final fam = RegExp(r"font-family\s*:\s*['\x22]?([^'\x22;]+)['\x22]?").firstMatch(body)?.group(1)?.trim() ?? 'UNKNOWN';
          final urlMatch = RegExp(r"url\(\s*['\x22]?([^'\x22)]+)['\x22]?\s*\)").firstMatch(body)?.group(1)?.trim();
          final wgt = RegExp(r'font-weight\s*:\s*([^;]+)').firstMatch(body)?.group(1)?.trim() ?? '400';
          final disp = RegExp(r'font-display\s*:\s*([^;]+)').firstMatch(body)?.group(1)?.trim() ?? 'missing';
          if (urlMatch != null) {
            final resolvedFontUrl = uri.resolve(urlMatch).toString();
            declarations.add(FontFaceDeclaration(
              cssUrl: cssUrl,
              family: fam,
              fontUrl: resolvedFontUrl,
              weight: wgt,
              fontDisplay: disp,
            ));
            countInFile++;
          }
        }
        print('  [PASS] CSS $cssUrl -> $countInFile @font-face declarations${importCount > 0 ? " (+$importCount @import followed)" : ""}');
      }

      // Group declarations by unique served font URL
      final byFontUrl = <String, List<FontFaceDeclaration>>{};
      for (final d in declarations) {
        byFontUrl.putIfAbsent(d.fontUrl, () => []).add(d);
      }

      // Check for unused/orphan files in local public/fonts if provided
      final orphanFiles = <String>[];
      if (localPublicFontsDir != null && Directory(localPublicFontsDir).existsSync()) {
        final declaredNames = byFontUrl.keys.map((u) => Uri.parse(u).pathSegments.last).toSet();
        for (final f in Directory(localPublicFontsDir).listSync().whereType<File>()) {
          final fname = f.uri.pathSegments.last;
          if ((fname.endsWith('.woff2') || fname.endsWith('.ttf')) && !declaredNames.contains(fname)) {
            orphanFiles.add(fname);
            // Still audit orphan disk fonts over live HTTP so nothing slips through!
            final orphanUrl = '$normalizedBase/fonts/$fname';
            byFontUrl.putIfAbsent(orphanUrl, () => []);
          }
        }
      }

      // 3. Audit every served font over live HTTP + full 5-engine Dart SFNT master audit
      print('\n────────────────────────────────────────────────────────────────────────────');
      print('  AUDITING ${byFontUrl.length} LIVE FONT BINARIES (HTTP + WOFF2 + 5-ENGINE SFNT)');
      print('────────────────────────────────────────────────────────────────────────────');

      final masterSearchDirs = _buildMasterSearchDirs(typefaceRoot);
      final results = <AuditedWebFontResult>[];
      final sortedUrls = byFontUrl.keys.toList()..sort();

      for (final fontUrl in sortedUrls) {
        final decls = byFontUrl[fontUrl]!;
        final uri = Uri.parse(fontUrl);
        final fileName = uri.pathSegments.last;
        final families = decls.map((d) => d.family).toSet().toList()..sort();
        final displays = decls.map((d) => d.fontDisplay).toSet().toList()..sort();
        final violations = <String>[];

        // Rule 7 body-UI ban check
        for (final d in decls) {
          final lower = '${d.family} $fileName'.toLowerCase();
          if ((lower.contains('fineliner') || lower.contains('chiseltip')) &&
              (d.weight.contains('400') || d.weight.contains('500') || d.weight.contains('600'))) {
            violations.add('Rule 7 violation: Fineliner/Chiseltip prohibited at body UI weight (${d.weight})');
          }
          if (d.fontDisplay != 'swap' && d.fontDisplay != 'optional') {
            violations.add('CSS @font-face for "${d.family}" missing font-display: swap (got "${d.fontDisplay}")');
          }
        }

        // Fetch live WOFF2 bytes over HTTP
        final resp = await _fetchBytes(client, uri);
        final status = resp?.statusCode ?? 0;
        final ct = resp?.headers['content-type'] ?? '';
        final corp = resp?.headers['cross-origin-resource-policy'] ?? '';
        final bytes = resp?.bytes ?? Uint8List(0);

        if (status != 200) violations.add('HTTP $status fetching $fontUrl');
        if (fileName.endsWith('.woff2') && !ct.contains('font/woff2')) {
          violations.add('Unexpected Content-Type "$ct" (expected font/woff2)');
        }
        if (corp != 'same-origin') {
          violations.add('Missing Cross-Origin-Resource-Policy: same-origin (got "$corp")');
        }

        var magicValid = false;
        var sfntTotalSize = 0;
        if (bytes.length >= 44 &&
            bytes[0] == 0x77 &&
            bytes[1] == 0x4F &&
            bytes[2] == 0x46 &&
            bytes[3] == 0x32) {
          magicValid = true;
          final bd = ByteData.sublistView(bytes);
          sfntTotalSize = bd.getUint32(16, Endian.big);
        } else {
          violations.add('Invalid WOFF2 magic bytes (expected wOF2)');
        }

        // Resolve authoritative TTF master on disk and run all 5 Dart Foundry auditors
        final masterTtf = _resolveMasterTtf(fileName, masterSearchDirs);
        FontProvenanceInfo? prov;
        var spectorPassed = false;
        var spectorPass = 0;
        var spectorTotal = 0;
        var spectorWarn = 0;
        var spectorFail = 0;
        final spectorIssues = <String>[];
        bool? varPassed;
        var varPass = 0;
        var varTotal = 0;
        var varWarn = 0;
        var varFail = 0;
        final varIssues = <String>[];
        var phinneyPassed = false;
        var phinneyMsg = 'Master TTF not found';
        var chengPassed = false;
        var luptonPassed = false;

        if (masterTtf == null) {
          violations.add('Authoritative TTF master not resolved for $fileName');
        } else {
          prov = inspectSfntProvenance(masterTtf);
          if (prov.hasLegacyMetadata) {
            violations.add('Rule 7 LEGACY FONT DETECTED: ${prov.versionString}');
          }
          if (prov.versionNumber != null && prov.versionNumber! < 3.1 && !fileName.startsWith('Gearhead')) {
            violations.add('Rule 7 version gate failed: ${prov.versionString} < 3.100');
          }
          if (prov.cmapCodepoints < 95) {
            violations.add('Incomplete glyphset: only ${prov.cmapCodepoints} cmap codepoints');
          }

          final fs = FoundrySpector.auditFont(masterTtf);
          spectorPassed = fs.passed;
          spectorPass = fs.passCount;
          spectorTotal = fs.checks.length;
          spectorWarn = fs.warnCount;
          spectorFail = fs.failCount;
          for (final c in fs.checks.where((x) => !x.isPass)) {
            spectorIssues.add('[${c.status.name.toUpperCase()}] ${c.checkId}: ${c.details}');
          }
          if (!fs.passed) violations.add('FoundrySpector failed ($spectorFail fails)');

          final tp = ThomasPhinneyAuditor.audit(masterTtf);
          phinneyPassed = tp.passed;
          phinneyMsg = tp.message;
          if (!tp.passed) violations.add('ThomasPhinney OTS failed: ${tp.message}');

          final kc = KarenChengAuditor.audit(masterTtf);
          chengPassed = kc.passed;
          if (!kc.passed) violations.add('KarenCheng anatomical audit failed');

          final el = EllenLuptonAuditor.audit(masterTtf);
          luptonPassed = el.passed;
          if (!el.passed) violations.add('EllenLupton acuity audit failed');

          if (prov.hasFvar) {
            final vs = VariableFoundrySpector.audit(masterTtf);
            varPassed = vs.passed;
            varPass = vs.passCount;
            varTotal = vs.checks.length;
            varWarn = vs.warnCount;
            varFail = vs.failCount;
            for (final c in vs.checks.where((x) => !x.isPass)) {
              varIssues.add('[${c.status.name.toUpperCase()}] ${c.id}: ${c.details}');
            }
            if (!vs.passed) violations.add('VarSpector failed ($varFail fails)');
          }
        }

        final res = AuditedWebFontResult(
          fontFileName: fileName,
          url: fontUrl,
          declaredFamilies: families,
          fontDisplays: displays,
          httpStatus: status,
          contentType: ct,
          corpHeader: corp,
          woff2Bytes: bytes.length,
          woff2MagicValid: magicValid,
          woff2SfntTotalSize: sfntTotalSize,
          masterTtfPath: masterTtf?.path,
          provenance: prov,
          spectorPassed: spectorPassed,
          spectorPass: spectorPass,
          spectorTotal: spectorTotal,
          spectorWarn: spectorWarn,
          spectorFail: spectorFail,
          spectorIssues: spectorIssues,
          varSpectorPassed: varPassed,
          varSpectorPass: varPass,
          varSpectorTotal: varTotal,
          varSpectorWarn: varWarn,
          varSpectorFail: varFail,
          varSpectorIssues: varIssues,
          phinneyPassed: phinneyPassed,
          phinneyMessage: phinneyMsg,
          chengPassed: chengPassed,
          luptonPassed: luptonPassed,
          gateViolations: violations,
        );
        results.add(res);

        final kb = (bytes.length / 1024.0).toStringAsFixed(1);
        final compPct = sfntTotalSize > 0
            ? '${((1.0 - bytes.length / sfntTotalSize) * 100.0).toStringAsFixed(0)}% compressed'
            : 'n/a';
        final varStr = varPassed == null ? 'Static' : 'VF VarSpector=$varPass/$varTotal(w:$varWarn)';
        final verStr = prov?.versionString ?? 'unknown';
        final cmapStr = prov != null ? '${prov.cmapCodepoints} cmap' : '? cmap';
        final famStr = families.isEmpty ? '(UNREFERENCED ORPHAN ON DISK)' : families.join(', ');

        print('  [${res.passed ? "PASS" : "FAIL"}] $fileName ($kb KB, $compPct) -> CSS: $famStr');
        print('         $verStr | $cmapStr | Spector=$spectorPass/$spectorTotal(w:$spectorWarn,f:$spectorFail) | $varStr | Phinney=$phinneyPassed | Cheng=$chengPassed | Lupton=$luptonPassed');
        for (final v in violations) {
          print('         [GATE VIOLATION] $v');
        }
        for (final issue in spectorIssues) {
          print('         [Spector] $issue');
        }
        for (final issue in varIssues) {
          print('         [VarSpector] $issue');
        }
      }

      if (orphanFiles.isNotEmpty) {
        print('\n  [NOTE] Unreferenced WOFF2 files present in public/fonts: ${orphanFiles.join(", ")}');
      }

      final passCount = results.where((r) => r.passed).length;

      // Cross-Font Site-Wide Metric Parity & Scale Contract Summary
      final caps = results
          .where((r) => r.provenance != null && r.provenance!.capHeight > 0)
          .map((r) => r.provenance!.capHeight)
          .toList();
      final upms = results
          .where((r) => r.provenance != null && r.provenance!.unitsPerEm > 0)
          .map((r) => r.provenance!.unitsPerEm)
          .toSet();
      final minCap = caps.isEmpty ? 0 : caps.reduce((a, b) => a < b ? a : b);
      final maxCap = caps.isEmpty ? 0 : caps.reduce((a, b) => a > b ? a : b);
      final capSpread = maxCap - minCap;
      final xhs = results
          .where((r) => r.provenance != null && r.provenance!.xHeight > 0)
          .map((r) => r.provenance!.xHeight)
          .toList();
      final minXh = xhs.isEmpty ? 0 : xhs.reduce((a, b) => a < b ? a : b);
      final maxXh = xhs.isEmpty ? 0 : xhs.reduce((a, b) => a > b ? a : b);
      final allHheaSynced = results.every((r) => r.provenance == null || r.provenance!.hheaTypoSynced);
      final parityOk = upms.length == 1 && upms.first == 1000 && capSpread <= 40 && allHheaSynced;
      if (!parityOk) {
        pageIssues.add('Site-wide Metric Parity drift: UPMs=$upms, CapHeight spread=$capSpread ($minCap..$maxCap), hheaSynced=$allHheaSynced');
      }

      final allGreen = pageIssues.isEmpty && passCount == results.length && results.isNotEmpty;

      print('\n============================================================================');
      print('  LIVE SITE DART FONT QUALITY GATE: $passCount / ${results.length} FONTS PASSED (${allGreen ? "ALL GREEN" : "ACTION NEEDED"})');
      print('  SITE METRIC PARITY CONTRACT: [${parityOk ? "PASS" : "FAIL"}] UPM=${upms.join(",")} | Cap=$minCap..$maxCap (${capSpread}u <= 40u) | xH=$minXh..$maxXh | hhea==OS/2=$allHheaSynced');
      print('  Pages Audited: ${htmlChecked.join(", ")} | CSS Files: ${discoveredCssUrls.length}');
      if (orphanFiles.isNotEmpty) {
        print('  Orphan Font Files: ${orphanFiles.length} (${orphanFiles.join(", ")})');
      }
      print('============================================================================\n');

      if (jsonOutPath != null) {
        final reportJson = {
          'auditedAtUtc': DateTime.now().toUtc().toIso8601String(),
          'targetOrigin': normalizedBase,
          'pagesChecked': htmlChecked,
          'cssFilesChecked': discoveredCssUrls.toList()..sort(),
          'pageIssues': pageIssues,
          'orphanFiles': orphanFiles,
          'metricParityContract': {
            'passed': parityOk,
            'unitsPerEmSet': upms.toList(),
            'capHeightMin': minCap,
            'capHeightMax': maxCap,
            'capHeightSpreadUpm': capSpread,
            'maxAllowedSpreadUpm': 40,
          },
          'summary': {
            'totalFonts': results.length,
            'passedFonts': passCount,
            'failedFonts': results.length - passCount,
            'allGreen': allGreen,
          },
          'fonts': results.map((r) => r.toJson()).toList(),
        };
        final outFile = File(jsonOutPath);
        outFile.parent.createSync(recursive: true);
        outFile.writeAsStringSync(const JsonEncoder.withIndent('  ').convert(reportJson));
        print('  [SAVED] Machine-readable Dart audit report -> ${outFile.path}\n');
      }

      return allGreen;
    } finally {
      client.close(force: true);
    }
  }

  /// Audits candidate Foundry Vault fonts on disk so only certified v3.1+ 0-fail
  /// faces enter horizons.philgear.dev.
  static void auditVaultCandidates({required String typefaceRoot}) {
    final home = Platform.environment['USERPROFILE'] ?? Platform.environment['HOME'] ?? '';
    final vaultDirs = [
      Directory('$typefaceRoot${Platform.pathSeparator}fonts${Platform.pathSeparator}foundry'),
      Directory('$typefaceRoot${Platform.pathSeparator}fonts${Platform.pathSeparator}ttf'),
      if (home.isNotEmpty) Directory('$home${Platform.pathSeparator}Dev${Platform.pathSeparator}pgphoto-fonts${Platform.pathSeparator}dist'),
    ];

    print('\n============================================================================');
    print('  POCKETGULL FOUNDRY VAULT: FULL CATALOG DART CERTIFICATION SCAN');
    print('============================================================================\n');

    final files = <File>[];
    for (final d in vaultDirs) {
      if (!d.existsSync()) continue;
      files.addAll(d.listSync().whereType<File>().where((f) => f.path.endsWith('.ttf')));
    }
    files.sort((a, b) => a.uri.pathSegments.last.compareTo(b.uri.pathSegments.last));

    var certified = 0;
    var warningsOnly = 0;
    var failed = 0;

    for (final f in files) {
      final name = f.uri.pathSegments.last;
      final prov = inspectSfntProvenance(f);
      final fs = FoundrySpector.auditFont(f);
      final tp = ThomasPhinneyAuditor.audit(f);
      final kc = KarenChengAuditor.audit(f);
      final el = EllenLuptonAuditor.audit(f);
      final vs = prov.hasFvar ? VariableFoundrySpector.audit(f) : null;

      final verOk = !prov.hasLegacyMetadata && (prov.versionNumber == null || prov.versionNumber! >= 3.1);
      final ok = verOk && fs.passed && tp.passed && kc.passed && el.passed && (vs == null || vs.passed);
      final cleanWarn = fs.warnCount == 0 && (vs == null || vs.warnCount == 0);

      if (ok && cleanWarn) {
        certified++;
      } else if (ok) {
        warningsOnly++;
      } else {
        failed++;
      }

      final tag = ok ? (cleanWarn ? '[A+ CERT]' : '[PASS*  ]') : '[FAIL   ]';
      final vsStr = vs == null ? 'Static' : 'VF ${vs.passCount}/${vs.checks.length}(w:${vs.warnCount},f:${vs.failCount})';
      print('  $tag ${name.padRight(34)} | ${prov.versionString.padRight(16)} | ${prov.cmapCodepoints.toString().padLeft(5)} cmap | Sp=${fs.passCount}/${fs.checks.length}(w:${fs.warnCount},f:${fs.failCount}) | $vsStr | Ph=${tp.passed} Ch=${kc.passed} Lu=${el.passed}');
    }

    print('\n============================================================================');
    print('  VAULT SUMMARY: $certified A+ Clean | $warningsOnly Pass w/ Warns | $failed Failed (Total ${files.length} TTFs)');
    print('============================================================================\n');
  }

  static FontProvenanceInfo inspectSfntProvenance(File ttfFile) {
    final bytes = ttfFile.readAsBytesSync();
    if (bytes.length < 12) {
      return const FontProvenanceInfo(
        versionString: 'INVALID',
        versionNumber: null,
        hasLegacyMetadata: true,
        hasFvar: false,
        cmapCodepoints: 0,
        numTables: 0,
        unitsPerEm: 0,
        capHeight: 0,
        xHeight: 0,
        typoAscender: 0,
        typoDescender: 0,
        hheaTypoSynced: false,
      );
    }
    final bd = ByteData.sublistView(bytes);
    final numTables = bd.getUint16(4, Endian.big);
    final tables = <String, (int, int)>{};
    for (var i = 0; i < numTables; i++) {
      final off = 12 + i * 16;
      if (off + 16 > bytes.length) break;
      final tag = String.fromCharCodes(bytes.sublist(off, off + 4));
      tables[tag] = (bd.getUint32(off + 8, Endian.big), bd.getUint32(off + 12, Endian.big));
    }

    var versionStr = 'Unknown';
    var hasLegacy = false;
    if (tables.containsKey('name')) {
      final (nameOff, nameLen) = tables['name']!;
      if (nameOff + 6 <= bytes.length) {
        final count = bd.getUint16(nameOff + 2, Endian.big);
        final strOffset = nameOff + bd.getUint16(nameOff + 4, Endian.big);
        for (var i = 0; i < count; i++) {
          final recOff = nameOff + 6 + i * 12;
          if (recOff + 12 > nameOff + nameLen || recOff + 12 > bytes.length) break;
          final platformId = bd.getUint16(recOff, Endian.big);
          final nameId = bd.getUint16(recOff + 6, Endian.big);
          final len = bd.getUint16(recOff + 8, Endian.big);
          final off = strOffset + bd.getUint16(recOff + 10, Endian.big);
          if (off + len > bytes.length) continue;
          final text = _decodeNameString(bytes, off, len, platformId);
          final lower = text.toLowerCase();
          if (lower.contains('font diner')) hasLegacy = true;
          if (nameId == 5 && (versionStr == 'Unknown' || platformId == 3)) {
            versionStr = text.trim();
          }
        }
      }
    }

    double? verNum;
    final vm = RegExp(r'(\d+\.\d+)').firstMatch(versionStr);
    if (vm != null) {
      verNum = double.tryParse(vm.group(1)!);
    }
    if (versionStr.contains('1.001') || versionStr.contains('2.000')) {
      hasLegacy = true;
    }

    final cmapCount = _countCmapCodepoints(bytes, bd, tables['cmap']);

    var unitsPerEm = 0;
    if (tables.containsKey('head') && tables['head']!.$1 + 20 <= bytes.length) {
      unitsPerEm = bd.getUint16(tables['head']!.$1 + 18, Endian.big);
    }
    var capHeight = 0;
    var xHeight = 0;
    var typoAsc = 0;
    var typoDesc = 0;
    if (tables.containsKey('OS/2')) {
      final (os2Off, os2Len) = tables['OS/2']!;
      if (os2Off + 72 <= bytes.length) {
        final os2Ver = bd.getUint16(os2Off, Endian.big);
        typoAsc = bd.getInt16(os2Off + 68, Endian.big);
        typoDesc = bd.getInt16(os2Off + 70, Endian.big);
        if (os2Ver >= 2 && os2Len >= 90 && os2Off + 90 <= bytes.length) {
          xHeight = bd.getInt16(os2Off + 86, Endian.big);
          capHeight = bd.getInt16(os2Off + 88, Endian.big);
        }
      }
    }

    var hheaSynced = false;
    if (tables.containsKey('hhea') && tables['hhea']!.$1 + 8 <= bytes.length) {
      final hheaOff = tables['hhea']!.$1;
      final hheaAsc = bd.getInt16(hheaOff + 4, Endian.big);
      final hheaDesc = bd.getInt16(hheaOff + 6, Endian.big);
      hheaSynced = (hheaAsc == typoAsc) && (hheaDesc == typoDesc);
    }

    return FontProvenanceInfo(
      versionString: versionStr,
      versionNumber: verNum,
      hasLegacyMetadata: hasLegacy,
      hasFvar: tables.containsKey('fvar'),
      cmapCodepoints: cmapCount,
      numTables: numTables,
      unitsPerEm: unitsPerEm,
      capHeight: capHeight,
      xHeight: xHeight,
      typoAscender: typoAsc,
      typoDescender: typoDesc,
      hheaTypoSynced: hheaSynced,
    );
  }

  static String _decodeNameString(Uint8List bytes, int off, int len, int platformId) {
    if (platformId == 3 || platformId == 0) {
      final units = <int>[];
      for (var i = 0; i + 1 < len; i += 2) {
        units.add((bytes[off + i] << 8) | bytes[off + i + 1]);
      }
      return String.fromCharCodes(units);
    }
    return String.fromCharCodes(bytes.sublist(off, off + len));
  }

  static int _countCmapCodepoints(Uint8List bytes, ByteData bd, (int, int)? cmapTable) {
    if (cmapTable == null) return 0;
    final (cmapOff, _) = cmapTable;
    if (cmapOff + 4 > bytes.length) return 0;
    final numSubtables = bd.getUint16(cmapOff + 2, Endian.big);
    final codepoints = <int>{};

    for (var i = 0; i < numSubtables; i++) {
      final rec = cmapOff + 4 + i * 8;
      if (rec + 8 > bytes.length) break;
      final subOff = cmapOff + bd.getUint32(rec + 4, Endian.big);
      if (subOff + 2 > bytes.length) continue;
      final fmt = bd.getUint16(subOff, Endian.big);
      if (fmt == 4 && subOff + 14 <= bytes.length) {
        final segCount = bd.getUint16(subOff + 6, Endian.big) ~/ 2;
        final endCodesOff = subOff + 14;
        final startCodesOff = endCodesOff + segCount * 2 + 2;
        if (startCodesOff + segCount * 2 > bytes.length) continue;
        for (var s = 0; s < segCount; s++) {
          final endC = bd.getUint16(endCodesOff + s * 2, Endian.big);
          final startC = bd.getUint16(startCodesOff + s * 2, Endian.big);
          if (startC == 0xFFFF && endC == 0xFFFF) continue;
          for (var cp = startC; cp <= endC; cp++) {
            codepoints.add(cp);
          }
        }
      } else if (fmt == 12 && subOff + 16 <= bytes.length) {
        final numGroups = bd.getUint32(subOff + 12, Endian.big);
        for (var g = 0; g < numGroups; g++) {
          final gOff = subOff + 16 + g * 12;
          if (gOff + 12 > bytes.length) break;
          final startC = bd.getUint32(gOff, Endian.big);
          final endC = bd.getUint32(gOff + 4, Endian.big);
          final span = endC - startC;
          if (span >= 0 && span < 65536) {
            for (var cp = startC; cp <= endC; cp++) {
              codepoints.add(cp);
            }
          }
        }
      }
    }
    return codepoints.length;
  }

  static List<Directory> _buildMasterSearchDirs(String typefaceRoot) {
    final home = Platform.environment['USERPROFILE'] ?? Platform.environment['HOME'] ?? '';
    return [
      if (home.isNotEmpty) Directory('$home${Platform.pathSeparator}Dev${Platform.pathSeparator}horizons.philgear.dev${Platform.pathSeparator}public${Platform.pathSeparator}downloads${Platform.pathSeparator}orthogonal-fonts'),
      Directory('$typefaceRoot${Platform.pathSeparator}fonts${Platform.pathSeparator}ttf'),
      Directory('$typefaceRoot${Platform.pathSeparator}fonts${Platform.pathSeparator}foundry'),
      Directory('$typefaceRoot${Platform.pathSeparator}experiments${Platform.pathSeparator}geararts-2k26${Platform.pathSeparator}GearheadGroovy${Platform.pathSeparator}fonts${Platform.pathSeparator}ttf'),
      if (home.isNotEmpty) Directory('$home${Platform.pathSeparator}Dev${Platform.pathSeparator}pgphoto-fonts${Platform.pathSeparator}dist'),
    ].where((d) => d.existsSync()).toList();
  }

  static File? _resolveMasterTtf(String woff2FileName, List<Directory> searchDirs) {
    final stem = woff2FileName.replaceAll(RegExp(r'\.(woff2|ttf|otf)$', caseSensitive: false), '');
    final candidateNames = <String>[
      '$stem.ttf',
      if (stem == 'GearheadGroovy-VF') 'GearheadGroovy-Regular.ttf',
    ];
    for (final dir in searchDirs) {
      for (final name in candidateNames) {
        final f = File('${dir.path}${Platform.pathSeparator}$name');
        if (f.existsSync()) return f;
      }
    }
    return null;
  }

  static Future<_HttpBytesResponse?> _fetchBytes(HttpClient client, Uri uri) async {
    try {
      final req = await client.getUrl(uri);
      final resp = await req.close();
      final builder = BytesBuilder(copy: false);
      await for (final chunk in resp) {
        builder.add(chunk);
      }
      final hdrs = <String, String>{};
      resp.headers.forEach((k, vals) {
        hdrs[k.toLowerCase()] = vals.join(', ');
      });
      return _HttpBytesResponse(resp.statusCode, hdrs, builder.takeBytes());
    } catch (_) {
      return null;
    }
  }
}

class _HttpBytesResponse {
  final int statusCode;
  final Map<String, String> headers;
  final Uint8List bytes;

  const _HttpBytesResponse(this.statusCode, this.headers, this.bytes);
}
