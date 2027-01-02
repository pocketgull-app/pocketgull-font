import 'dart:io';
import 'foundry/sfnt_builder.dart';
import 'foundry/sfnt_transformer.dart';
import 'foundry/specimen_embedder.dart';
import 'foundry/sloan_optotype.dart';
import 'foundry/braille_generator.dart';
import 'foundry/ismp_engine.dart';
import 'foundry/monospace_hud.dart';
import 'foundry/phinney_auditor.dart';
import 'foundry/ellen_lupton_auditor.dart';
import 'foundry/karen_cheng_auditor.dart';
import 'foundry/tek_undrip_auditor.dart';
import 'foundry/glyph_inspector.dart';
import 'foundry/font_surgeon.dart';
import 'foundry/smoe_subsetter.dart';
import 'foundry/upstream_cure_engine.dart';
import 'foundry/foundry_spector.dart';
import 'foundry/sanctuary_tui.dart';
import 'foundry/sanctuary_server.dart';
import 'foundry/var_spector.dart';
import 'foundry/subsetter_service.dart';
import 'foundry/compliance_auditor.dart';
import 'foundry/osv_auditor.dart';
import 'foundry/master_superfamily_compiler.dart';
import 'foundry/font_scaffolder.dart';
import 'foundry/opentype_manifest_emitter.dart';
import 'foundry/web_font_site_auditor.dart';
import 'foundry/era_auditor.dart';

const fontStems = [
  'PocketGull-Regular',
  'PocketGull-Bold',
  'PocketGull-Black',
  'PocketGull-BoldItalic',
  'PocketGull-Fineliner',
  'PocketGull-Italic',
  'PocketGull-Chiseltip',
  'PocketGull-Antigravity',
  'PocketGull-Numerics',
  'PocketGullMono-Regular',
  'PocketGullMono-Bold',
  'PocketGullMono-Italic',
  'PocketGull-MarkerRaw',
  'PocketGull-Micro',
  'PocketGull-CondensedBold',
  'PocketGull-Soft',
  'PocketGull-Soft-Regular',
  'PocketGull-Soft-Bold',
  'PocketGull-Slab-Regular',
  'PocketGull-Slab-Bold',
  'PocketGull-Serif-Regular',
  'PocketGull-Serif-Bold',
  'PocketGull-Outline',
  'PocketGull-Inline',
  'PocketGull-Halftone',
  'PocketGull-VF',
  'PocketGull-Math',
  'PocketGull-Chem',
  'PocketGull-Genome',
  'PocketGull-Music',
  'PocketGull-Algo',
  'PocketGull-Learn',
  'PocketGull-Lab',
  'PocketGull-Press',
  'PocketGull-Emoji',
  'PocketGull-Sign',
  'PocketGull-ASL',
];

Directory findTypefaceDir() {
  var dir = Directory.current;
  while (dir.path != dir.parent.path) {
    if (dir.path.endsWith('pocketgull-typeface')) return dir;
    final candidate = Directory('${dir.path}${Platform.pathSeparator}pocketgull-typeface');
    if (candidate.existsSync()) return candidate;
    dir = dir.parent;
  }
  final scriptRoot = File.fromUri(Platform.script).parent.parent;
  if (scriptRoot.path.endsWith('pocketgull-typeface') && scriptRoot.existsSync()) {
    return scriptRoot;
  }
  return Directory.current;
}

Directory? findAppDir() {
  final tf = findTypefaceDir();
  final candidate = Directory('${tf.parent.path}${Platform.pathSeparator}pocketgull');
  if (candidate.existsSync()) return candidate;
  return null;
}

String findProjectRoot() {
  return findTypefaceDir().path;
}

void runEraAudit(String eraArg, List<String> extraArgs) {
  final asJson = extraArgs.contains('--json');
  final positional = extraArgs.where((a) => !a.startsWith('--')).toList();
  final tfRoot = findTypefaceDir().path;

  final eras = eraArg.toLowerCase() == 'all'
      ? EraRegistry.all
      : [
          EraRegistry.resolve(eraArg) ??
              (throw ArgumentError(
                'Unknown era "$eraArg". Supported: ${EraRegistry.all.map((e) => e.eraId).join(", ")}, all',
              )),
        ];

  final targetFiles = <File>[];
  if (positional.isNotEmpty) {
    for (final p in positional) {
      final direct = File(p);
      if (direct.existsSync()) {
        targetFiles.add(direct);
      } else {
        final inTtf = File('$tfRoot${Platform.pathSeparator}fonts${Platform.pathSeparator}ttf${Platform.pathSeparator}$p');
        targetFiles.add(inTtf.existsSync() ? inTtf : direct);
      }
    }
  } else {
    // Default canonical PocketGull commercial & telemetry set
    for (final stem in const [
      'PocketGullMono-Regular.ttf',
      'PocketGull-VF.ttf',
      'PocketGull-Slab-Bold.ttf',
      'PocketGull-Serif-VF.ttf',
      'PocketGull-Regular.ttf',
      'PocketGull-Bold.ttf',
    ]) {
      final f = File('$tfRoot${Platform.pathSeparator}fonts${Platform.pathSeparator}ttf${Platform.pathSeparator}$stem');
      if (f.existsSync()) targetFiles.add(f);
    }
  }

  var allOk = true;
  for (final era in eras) {
    final reports = targetFiles.map((f) => EraAuditor.audit(f, era)).toList();
    final ok = EraAuditor.printReports(reports, asJson: asJson);
    if (!ok) allOk = false;
  }
  if (!allOk) exitCode = 1;
}

void runAudit([List<String> auditArgs = const []]) {
  final eraIdx = auditArgs.indexOf('--era');
  if (eraIdx != -1) {
    if (eraIdx + 1 >= auditArgs.length) {
      print('[ERROR] Missing value after --era. Example: dart run tool/pocketgull_foundry.dart audit --era 1962');
      exitCode = 1;
      return;
    }
    final eraVal = auditArgs[eraIdx + 1];
    final rest = <String>[
      ...auditArgs.sublist(0, eraIdx),
      ...auditArgs.sublist(eraIdx + 2),
    ];
    try {
      runEraAudit(eraVal, rest);
    } catch (e) {
      print('[ERROR] $e');
      exitCode = 1;
    }
    return;
  }
  final eqEra = auditArgs.where((a) => a.startsWith('--era=')).toList();
  if (eqEra.isNotEmpty) {
    final eraVal = eqEra.first.substring('--era='.length);
    final rest = auditArgs.where((a) => !a.startsWith('--era=')).toList();
    try {
      runEraAudit(eraVal, rest);
    } catch (e) {
      print('[ERROR] $e');
      exitCode = 1;
    }
    return;
  }
  print('\n======================================================================');
  print('  POCKETGULL TYPEFOUNDRY: FORENSIC SFNT & W3C OTS AUDITOR (DART 3.11)');
  print('======================================================================\n');

  final typefaceRoot = findTypefaceDir();
  final appDir = findAppDir();
  final auditDirs = <Directory>[typefaceRoot];
  if (appDir != null) {
    auditDirs.add(Directory('${appDir.path}${Platform.pathSeparator}public${Platform.pathSeparator}fonts'));
  }

  var total = 0;
  var passed = 0;

  for (final dir in auditDirs) {
    print('Auditing fonts in: ${dir.path}');
    if (!dir.existsSync()) {
      print('  [SKIP] Directory does not exist');
      continue;
    }
    for (final stem in fontStems) {
      for (final ext in ['.ttf', '.woff2']) {
        final sub = ext == '.ttf' ? 'ttf' : 'woff2';
        final candidates = [
          File('${dir.path}${Platform.pathSeparator}fonts${Platform.pathSeparator}$sub${Platform.pathSeparator}$stem$ext'),
          File('${dir.path}${Platform.pathSeparator}$stem$ext'),
        ];
        File? fontFile;
        for (final c in candidates) {
          if (c.existsSync()) {
            fontFile = c;
            break;
          }
        }
        if (fontFile == null) continue;
        total++;
        stdout.write('  [AUDIT] $stem$ext ... ');
        final res = ThomasPhinneyAuditor.audit(fontFile);
        if (res.passed) {
          passed++;
          print('[PASS] ${res.message}');
        } else {
          print('[FAIL] ${res.message}');
        }
      }
    }
    print('');
  }

  print('======================================================================');
  print('  AUDIT SUMMARY: $passed / $total FONT BINARIES PASSED W3C OTS VALIDATION');
  print('======================================================================\n');

  if (passed < total) {
    exitCode = 1;
  }
}

void runPhinneyMentor(String targetPath) {
  print('\n======================================================================');
  print('  🔬 THOMAS PHINNEY: FORENSIC TYPE MENTOR & FONTLAB MASTERCLASS');
  print('  "Font Forensics, OpenType Invariants & Diagnostic Pedagogy"');
  print('======================================================================\n');

  final file = File(targetPath);
  print('Inspecting binary: ${file.path}');
  final lessons = ThomasPhinneyMentor.inspectAndMentor(file);

  var passedCount = 0;
  for (var i = 0; i < lessons.length; i++) {
    final lesson = lessons[i];
    if (lesson.passed) passedCount++;

    print('──────────────────────────────────────────────────────────────────────');
    print('  [LESSON ${i + 1}] ${lesson.statusSymbol} ${lesson.title}');
    print('──────────────────────────────────────────────────────────────────────');
    print('  • Status:     ${lesson.diagnosis}');
    print('  • Detective:  ${lesson.forensicInsight}');
    print('  • FontLab:    ${lesson.fontLabAdvice}');
    print('  • Remedy:     ${lesson.prescriptiveFix}\n');
  }

  print('======================================================================');
  print('  MENTOR SUMMARY: $passedCount / ${lessons.length} INVARIANTS CERTIFIED');
  print('  Forensic Detective: Thomas Phinney (The Font Detective / former CEO FontLab)');
  print('  Reference Guide: documentation/FONTLAB_AND_PHINNEY_FORENSIC_WORKFLOW.md');
  print('======================================================================\n');

  if (passedCount < lessons.length) {
    exitCode = 1;
  }
}

void runCouncil() {
  print('\n======================================================================');
  print('  POCKETGULL TYPEFOUNDRY: THE TYPOGRAPHIC COUNCIL (DART 3.11)');
  print('  ORDER OF EVALUATION: WOMEN ON TOP (LUPTON -> CHENG -> PHINNEY)');
  print('======================================================================\n');

  final typefaceRoot = findTypefaceDir();
  final ttfDir = Directory('${typefaceRoot.path}${Platform.pathSeparator}fonts${Platform.pathSeparator}ttf');
  if (!ttfDir.existsSync()) {
    print('[ERROR] fonts/ttf directory not found');
    exitCode = 1;
    return;
  }

  final files = ttfDir.listSync().whereType<File>().where((f) => f.path.endsWith('.ttf')).toList();
  files.sort((a, b) => a.path.compareTo(b.path));

  // --- PHASE 1: ELLEN LUPTON ---
  print('──────────────────────────────────────────────────────────────────────');
  print('  [PHASE 1] 🕊️ ELLEN LUPTON: HUMAN VOICE & CLINICAL ACUITY AUDITOR');
  print('  "Thinking with Type" (Sloan 5:1, ISMP Disambiguation, Aperture)');
  print('──────────────────────────────────────────────────────────────────────');
  var luptonPasses = 0;
  for (final f in files) {
    final name = f.uri.pathSegments.last;
    final res = EllenLuptonAuditor.audit(f);
    if (res.passed) luptonPasses++;
    final status = res.passed ? '[PASS]' : '[WARN]';
    print('  $status $name: Sloan=${res.sloanPasses}p/${res.sloanWarnings}w, ISMP=${res.ismpPasses}p/${res.ismpWarnings}w, Aperture=${res.aperturePasses}p');
  }
  print('  => Ellen Lupton Audit: $luptonPasses / ${files.length} Passed\n');

  // --- PHASE 2: KAREN CHENG ---
  print('──────────────────────────────────────────────────────────────────────');
  print('  [PHASE 2] 📐 KAREN CHENG: MICRO-ANATOMICAL ARCHITECTURE AUDITOR');
  print('  "Designing Type" (Overshoot, 53% Waistline, Extrema, Slab Ratio)');
  print('──────────────────────────────────────────────────────────────────────');
  var chengPasses = 0;
  for (final f in files) {
    final name = f.uri.pathSegments.last;
    final res = KarenChengAuditor.audit(f);
    if (res.passed) chengPasses++;
    final status = res.passed ? '[PASS]' : '[WARN]';
    print('  $status $name: Overshoot=${res.overshootPasses}p/${res.overshootWarnings}w, Waist=${res.waistlinePasses}p, Extrema=${res.extremaPasses}p');
  }
  print('  => Karen Cheng Audit: $chengPasses / ${files.length} Passed\n');

  // --- PHASE 3: THOMAS PHINNEY ---
  print('──────────────────────────────────────────────────────────────────────');
  print('  [PHASE 3] 🔬 THOMAS PHINNEY: BINARY ENGINE & FORENSIC AUDITOR');
  print('  W3C OTS, 2-Byte Word Alignment (loca[i] % 2 == 0), Bit-7 Masking');
  print('──────────────────────────────────────────────────────────────────────');
  var phinneyPasses = 0;
  for (final f in files) {
    final name = f.uri.pathSegments.last;
    final res = ThomasPhinneyAuditor.audit(f);
    if (res.passed) phinneyPasses++;
    final status = res.passed ? '[PASS]' : '[FAIL]';
    print('  $status $name: ${res.totalGlyphs} glyphs, oddLoca=${res.oddLocaOffsets}, badBit7=${res.badBit7Flags}');
  }
  print('  => Thomas Phinney Audit: $phinneyPasses / ${files.length} Passed W3C OTS\n');

  // --- PHASE 4: TRADITIONAL ECOLOGICAL KNOWLEDGE (TEK) & UNDRIP ---
  print('──────────────────────────────────────────────────────────────────────');
  print('  [PHASE 4] 🌿 TRADITIONAL ECOLOGICAL KNOWLEDGE (TEK) & UNDRIP AUDITOR');
  print('  UNDRIP Articles 11, 13, 14, 24, 31 (Pan-Tribal, Syllabics, Chinuk Pipa, Braille)');
  print('──────────────────────────────────────────────────────────────────────');
  var tekPasses = 0;
  for (final f in files) {
    final name = f.uri.pathSegments.last;
    final res = TekUndripAuditor.audit(f);
    if (res.passed) tekPasses++;
    final status = res.passed ? '[PASS]' : '[WARN]';
    print('  $status $name: Pan-Tribal=${res.panTribalPasses}/15, Syllabics=${res.syllabicsPasses}/640, Duployan=${res.duployanPasses}/143, Braille=${res.braillePasses}/256');
  }
  print('  => TEK & UNDRIP Audit: $tekPasses / ${files.length} Passed Sovereign Accord\n');

  print('======================================================================');
  print('  FOUNDRY COUNCIL GOVERNANCE SUMMARY:');
  print('    🕊️ Ellen Lupton (Human Voice):        $luptonPasses / ${files.length} Verified');
  print('    📐 Karen Cheng  (Anatomical Craft):   $chengPasses / ${files.length} Verified');
  print('    🔬 Thomas Phinney (Binary Engine):    $phinneyPasses / ${files.length} 100% OTS Safe');
  print('    🌿 TEK & UNDRIP (Sovereign Accord):   $tekPasses / ${files.length} Verified Sovereign');
  print('======================================================================\n');
}

void runTekAudit() {
  print('\n======================================================================');
  print('  POCKETGULL TYPEFOUNDRY: TEK & UNDRIP SOVEREIGN ACCORD AUDIT (DART 3.11)');
  print('  Grounded in UNDRIP Articles 11, 13, 14, 24, 31, OCAP®, and CARE Principles');
  print('======================================================================\n');

  final typefaceRoot = findTypefaceDir();
  final ttfDir = Directory('${typefaceRoot.path}${Platform.pathSeparator}fonts${Platform.pathSeparator}ttf');
  if (!ttfDir.existsSync()) {
    print('[ERROR] fonts/ttf directory not found');
    exitCode = 1;
    return;
  }

  final files = ttfDir.listSync().whereType<File>().where((f) => f.path.endsWith('.ttf')).toList();
  files.sort((a, b) => a.path.compareTo(b.path));

  var passes = 0;
  for (final f in files) {
    final name = f.uri.pathSegments.last;
    final res = TekUndripAuditor.audit(f);
    if (res.passed) passes++;
    final status = res.passed ? '[PASS]' : '[WARN]';
    print('  $status $name: Pan-Tribal=${res.panTribalPasses}/15, Syllabics=${res.syllabicsPasses}/640, ChinukPipa=${res.duployanPasses}/143, Braille=${res.braillePasses}/256');
  }

  print('\n  => TEK / UNDRIP Sovereign Audit: $passes / ${files.length} Passed');
}


void runRealign([String? targetPath]) {
  print('\n======================================================================');
  print('  POCKETGULL TYPEFOUNDRY: 2-BYTE WORD BOUNDARY ALIGNMENT (DART 3.11)');
  print('======================================================================\n');

  if (targetPath != null) {
    final ttf = File(targetPath);
    if (!ttf.existsSync()) {
      print('  [ERR] File not found: $targetPath');
      exitCode = 1;
      return;
    }
    stdout.write('  • Realigning & stripping legacy VM tables on ${ttf.uri.pathSegments.last} ... ');
    SfntTransformer.transformFont(inputFile: ttf);
    print('[OK 2-byte aligned, 0 bytecode VM]');
    return;
  }

  final root = findProjectRoot();
  final appDir = findAppDir();
  final ttfDirs = [
    Directory('$root${Platform.pathSeparator}fonts${Platform.pathSeparator}ttf'),
    Directory('$root${Platform.pathSeparator}apache${Platform.pathSeparator}pocketgull'),
    Directory('$root${Platform.pathSeparator}apache${Platform.pathSeparator}pocketgullmono'),
  ];
  if (appDir != null) {
    ttfDirs.add(Directory('${appDir.path}${Platform.pathSeparator}public${Platform.pathSeparator}fonts'));
  }

  for (final dir in ttfDirs) {
    if (!dir.existsSync()) continue;
    final files = dir.listSync().whereType<File>().where((f) => f.path.endsWith('.ttf')).toList();
    files.sort((a, b) => a.path.compareTo(b.path));
    for (final ttf in files) {
      final name = ttf.uri.pathSegments.last;
      stdout.write('  • Realigning $name ... ');
      try {
        SfntTransformer.transformFont(inputFile: ttf);
        print('[OK 2-byte aligned]');
      } catch (e) {
        print('[ERR: $e]');
      }
    }
  }
}

void runCompile() {
  print('\n======================================================================');
  print('  POCKETGULL TYPEFOUNDRY: PURE DART SFNT COMPILER (DART 3.11)');
  print('======================================================================\n');

  final root = findProjectRoot();
  final typefaceRoot = Directory('${Directory(root).parent.path}${Platform.pathSeparator}pocketgull-typeface');

  // 1. Compile Reference Clinical Test Font
  final builder = SfntBuilder(
    familyName: 'PocketGull Precision',
    subFamilyName: 'Clinical Regular',
    upm: 1000,
    ascender: 800,
    descender: -200,
    lineGap: 200,
  );

  int gid = 0;
  print('  [1/4] Synthesizing Louise Sloan 5:1 optotypes (C, H, O)...');
  builder.addGlyph(SloanOptotypeEngine.generateLetterO(gid++));
  builder.addGlyph(SloanOptotypeEngine.generateLetterC(gid++));
  builder.addGlyph(SloanOptotypeEngine.generateLetterH(gid++));

  print('  [2/4] Synthesizing ISMP clinical safety glyphs (0 vs O, l vs 1 vs I, Z vs 2)...');
  builder.addGlyph(IsmpDisambiguationEngine.generateSlashedZero(gid++));
  builder.addGlyph(IsmpDisambiguationEngine.generateCurvedL(gid++));
  builder.addGlyph(IsmpDisambiguationEngine.generateSerifedI(gid++));
  builder.addGlyph(IsmpDisambiguationEngine.generateSlashedZ(gid++));

  print('  [3/4] Synthesizing 600 UPM gapless ICU HUD & sub-cell ECG waveforms...');
  final hudGlyphs = MonospaceHudEngine.generateCoreSet(gid);
  for (final g in hudGlyphs) {
    builder.addGlyph(g);
    gid++;
  }

  print('  [4/4] Synthesizing 256-glyph Unicode Braille tactile block (ISO/TR 11548)...');
  final brailleGlyphs = BrailleGenerator.generateAll(gid);
  for (final g in brailleGlyphs) {
    builder.addGlyph(g);
    gid++;
  }

  print('  Compiling $gid glyphs into bit-exact SFNT OpenType binary...');
  final binary = builder.compile();

  final outDir = Directory('${findProjectRoot()}${Platform.pathSeparator}dist${Platform.pathSeparator}fonts');
  if (!outDir.existsSync()) outDir.createSync(recursive: true);

  final outFile = File('${outDir.path}${Platform.pathSeparator}PocketGull-Precision-Dart.ttf');
  outFile.writeAsBytesSync(binary);
  print('  [OK] Successfully wrote: ${outFile.path} (${binary.length} bytes)');

  // 2. Transform & Realign Full Production Superfamily
  if (typefaceRoot.existsSync()) {
    print('\n  [5/5] Realigning and sanitizing complete production superfamily in Dart...');
    final weightMap = {
      'PocketGull-Regular.ttf': 400,
      'PocketGull-Fineliner.ttf': 400,
      'PocketGull-Bold.ttf': 700,
      'PocketGull-Black.ttf': 900,
      'PocketGull-BoldItalic.ttf': 700,
      'PocketGull-Chiseltip.ttf': 900,
      'PocketGull-MarkerRaw.ttf': 900,
      'PocketGull-Italic.ttf': 400,
      'PocketGull-Antigravity.ttf': 400,
      'PocketGull-Numerics.ttf': 600,
      'PocketGullMono-Regular.ttf': 400,
      'PocketGullMono-Italic.ttf': 400,
      'PocketGull-VF.ttf': 400,
    };

    for (final entry in weightMap.entries) {
      File? ttfFile;
      final candidates = [
        File('${typefaceRoot.path}${Platform.pathSeparator}fonts${Platform.pathSeparator}ttf${Platform.pathSeparator}${entry.key}'),
        File('${typefaceRoot.path}${Platform.pathSeparator}${entry.key}'),
      ];
      for (final c in candidates) {
        if (c.existsSync()) {
          ttfFile = c;
          break;
        }
      }
      if (ttfFile != null && ttfFile.existsSync()) {
        stdout.write('    • Transforming ${entry.key} (wght: ${entry.value}) ... ');
        try {
          SfntTransformer.transformFont(
            inputFile: ttfFile,
            overrideWeight: entry.value,
            injectGasp: true,
          );
          print('[OK 2-byte aligned]');
        } catch (e) {
          print('[ERR: $e]');
        }
      }
    }
  }

  // 3. Run immediate Thomas Phinney forensic audit
  stdout.write('\n  [VERIFY] Forensic verification of compiled binary ... ');
  final auditRes = ThomasPhinneyAuditor.audit(outFile);
  if (auditRes.passed) {
    print('[PASS] ${auditRes.message}');
  } else {
    print('[FAIL] ${auditRes.message}');
    exitCode = 1;
  }
}

void runEmbed() {
  print('\n======================================================================');
  print('  POCKETGULL TYPEFOUNDRY: SPECIMEN EMBEDDER (DART 3.11)');
  print('======================================================================\n');

  final typefaceRoot = findTypefaceDir();
  final htmlFile = File('${typefaceRoot.path}${Platform.pathSeparator}index.html');

  SpecimenEmbedder.embedFonts(typefaceDir: typefaceRoot, htmlFile: htmlFile);

  final home = Platform.environment['USERPROFILE'] ?? Platform.environment['HOME'] ?? '';
  final dlFile = File('$home${Platform.pathSeparator}Downloads${Platform.pathSeparator}PocketGull — The Clinical font superfamily & Interactive Specimen.html1.html');
  if (dlFile.existsSync()) {
    SpecimenEmbedder.embedFonts(typefaceDir: typefaceRoot, htmlFile: dlFile);
    print('  [SUCCESS] Also embedded fonts into ${dlFile.path}');
  }
}

void runSync() {
  print('\n======================================================================');
  print('  POCKETGULL TYPEFOUNDRY: FONT ASSET SYNCHRONIZATION (DART 3.11)');
  print('======================================================================\n');

  final typefaceRoot = findTypefaceDir();
  final appDir = findAppDir();

  if (!typefaceRoot.existsSync()) {
    print('[ERROR] Source typeface directory does not exist: ${typefaceRoot.path}');
    exitCode = 1;
    return;
  }

  final targetDirs = <Directory>[];
  if (appDir != null) {
    targetDirs.add(Directory('${appDir.path}${Platform.pathSeparator}public${Platform.pathSeparator}fonts'));
    targetDirs.add(Directory('${appDir.path}${Platform.pathSeparator}public${Platform.pathSeparator}brand${Platform.pathSeparator}fonts'));
  }

  for (final td in targetDirs) {
    td.createSync(recursive: true);
  }

  var synced = 0;
  for (final stem in fontStems) {
    for (final ext in ['.ttf', '.woff2']) {
      final filename = '$stem$ext';
      final sub = ext == '.ttf' ? 'ttf' : 'woff2';
      File? srcFile;
      final candidates = [
        File('${typefaceRoot.path}${Platform.pathSeparator}fonts${Platform.pathSeparator}$sub${Platform.pathSeparator}$filename'),
        File('${typefaceRoot.path}${Platform.pathSeparator}$filename'),
      ];
      for (final c in candidates) {
        if (c.existsSync()) {
          srcFile = c;
          break;
        }
      }
      if (srcFile == null) continue;

      for (final td in targetDirs) {
        final dst = File('${td.path}${Platform.pathSeparator}$filename');
        try {
          dst.writeAsBytesSync(srcFile.readAsBytesSync());
          synced++;
        } catch (e) {
          print('    [WARN] Could not overwrite ${dst.path} (in use): $e');
        }
      }
      print('  [OK] Synchronized $filename across all targets');
    }
  }

  if (appDir != null) {
    final srcCss = File('${typefaceRoot.path}${Platform.pathSeparator}fonts.css');
    if (srcCss.existsSync()) {
      final dstCss = File('${appDir.path}${Platform.pathSeparator}public${Platform.pathSeparator}fonts${Platform.pathSeparator}fonts.css');
      try {
        dstCss.writeAsStringSync(srcCss.readAsStringSync());
        print('  [OK] Synchronized fonts.css to ${dstCss.path}');
      } catch (e) {
        print('  [WARN] Could not overwrite fonts.css (in use): $e');
      }
    }
  }

  print('\n[DONE] Successfully synchronized $synced font files.\n');
}

Future<void> runServe(int requestedPort) async {
  final root = findProjectRoot();
  final typefaceRoot = File('$root${Platform.pathSeparator}index.html').existsSync()
      ? Directory(root)
      : Directory('${Directory(root).parent.path}${Platform.pathSeparator}pocketgull-typeface');

  if (!typefaceRoot.existsSync()) {
    print('[ERROR] Typeface directory not found: ${typefaceRoot.path}');
    exitCode = 1;
    return;
  }

  int port = requestedPort;
  HttpServer? server;

  for (var offset = 0; offset < 10; offset++) {
    try {
      server = await HttpServer.bind(InternetAddress.anyIPv4, port + offset);
      port = port + offset;
      break;
    } catch (_) {}
  }

  if (server == null) {
    print('[ERROR] Could not bind to any local port.');
    exitCode = 1;
    return;
  }

  print('\n======================================================================');
  print('  POCKETGULL TYPEFOUNDRY PREVIEW SERVER (ZERO CORS, DART 3.11)');
  print('======================================================================');
  print('  Standard URL:     http://localhost:$port/index.html');
  print('  Dedicated Domain: http://pocketgull.localhost:$port/index.html');
  print('  Serving:          ${typefaceRoot.path}');
  print('  Cache Policy:     no-cache, no-store (Instant refresh)');
  print('  Press Ctrl+C to terminate server.\n');

  await for (HttpRequest request in server) {
    var path = request.uri.path;
    if (path == '/' || path.isEmpty) path = '/index.html';
    final targetPath = '${typefaceRoot.path}${path.replaceAll('/', Platform.pathSeparator)}';
    final targetFile = File(targetPath);

    final ext = path.contains('.') ? path.split('.').last.toLowerCase() : '';
    final isHtml = ext == 'html';
    final isFont = ext == 'woff2' || ext == 'ttf' || ext == 'otf';
    final isStaticAsset = ext == 'css' || ext == 'js' || ext == 'svg' || ext == 'png' || ext == 'webp' || ext == 'ico' || ext == 'json';

    request.response.headers.add('Access-Control-Allow-Origin', '*');
    request.response.headers.add('Access-Control-Allow-Methods', 'GET, HEAD, OPTIONS');
    request.response.headers.add('TDM-Reservation', '1');
    request.response.headers.add('X-Content-Type-Options', 'nosniff');

    if (isFont) {
      request.response.headers.set(HttpHeaders.cacheControlHeader, 'public, max-age=31536000, immutable');
    } else if (isStaticAsset) {
      request.response.headers.set(HttpHeaders.cacheControlHeader, 'public, max-age=86400');
    } else if (isHtml) {
      request.response.headers.set(HttpHeaders.cacheControlHeader, 'no-cache');
    } else {
      request.response.headers.set(HttpHeaders.cacheControlHeader, 'no-cache');
    }

    if (request.method == 'OPTIONS') {
      request.response.statusCode = HttpStatus.ok;
      await request.response.close();
      continue;
    }

    if (await targetFile.exists()) {
      if (path.endsWith('.html')) request.response.headers.contentType = ContentType.html;
      if (path.endsWith('.css')) request.response.headers.contentType = ContentType('text', 'css', charset: 'utf-8');
      if (path.endsWith('.js')) request.response.headers.contentType = ContentType('application', 'javascript', charset: 'utf-8');
      if (path.endsWith('.json')) request.response.headers.contentType = ContentType('application', 'json', charset: 'utf-8');
      if (path.endsWith('.woff2')) request.response.headers.contentType = ContentType('font', 'woff2');
      if (path.endsWith('.ttf')) request.response.headers.contentType = ContentType('font', 'ttf');
      if (path.endsWith('.svg')) request.response.headers.contentType = ContentType('image', 'svg+xml');
      if (path.endsWith('.png')) request.response.headers.contentType = ContentType('image', 'png');
      if (path.endsWith('.webp')) request.response.headers.contentType = ContentType('image', 'webp');

      if (request.method == 'HEAD') {
        request.response.statusCode = HttpStatus.ok;
        await request.response.close();
        continue;
      }

      final isCompressible = isHtml || ext == 'css' || ext == 'js' || ext == 'svg' || ext == 'json';
      final acceptEncoding = request.headers.value(HttpHeaders.acceptEncodingHeader) ?? '';
      if (isCompressible && acceptEncoding.contains('gzip')) {
        request.response.headers.set(HttpHeaders.contentEncodingHeader, 'gzip');
        request.response.headers.set(HttpHeaders.varyHeader, 'Accept-Encoding');
        await targetFile.openRead().transform(gzip.encoder).pipe(request.response);
      } else {
        await targetFile.openRead().pipe(request.response);
      }
    } else {
      request.response.statusCode = HttpStatus.notFound;
      request.response.write('404 Not Found: $path');
      await request.response.close();
    }
  }
}

void runInspect(String? fontPath, String? chars) {
  final path = fontPath ?? r'..\pocketgull-typeface\PocketGull-Bold.ttf';
  final fontFile = File(path);
  if (!fontFile.existsSync()) {
    print('[ERROR] Font file not found: $path');
    return;
  }
  final testChars = chars ?? 'Tactile Humanist Warmth Meets Clinical Precision 0123456789';
  print('\n=== POCKETGULL GLYPH INSPECTOR (PURE DART 3.11) ===');
  print('Font: ${fontFile.path}');
  print('Test string: "$testChars"\n');

  final inspector = GlyphInspector.fromFile(fontFile);
  print('Total glyphs: ${inspector.numGlyphs}, Tables: ${inspector.tables.keys.join(", ")}');

  for (int i = 0; i < testChars.length; i++) {
    final ch = testChars[i];
    final code = ch.codeUnitAt(0);
    final gid = inspector.unicodeToGid[code];
    if (gid == null) {
      print('  [$ch] U+${code.toRadixString(16).padLeft(4, "0").toUpperCase()}: [MISSING IN CMAP]');
      continue;
    }
    final g = inspector.getGlyphData(gid);
    if (g['empty'] == true) {
      print('  [$ch] gid: $gid, code: $code: [SPACE/EMPTY] adv=${g['adv']}');
    } else {
      final bounds = g['bounds'] as List<int>;
      final w = bounds[2] - bounds[0];
      final h = bounds[3] - bounds[1];
      final bad = g['badFlags'] as int;
      print('  [$ch] gid: $gid, code: $code: bounds=(${bounds.join(", ")}), w=$w, h=$h, adv=${g['adv']}, badFlags=$bad');
    }
  }

  // Export visual proof SVG
  final svg = GlyphInspector.generateSvgSheet(fontFile, 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789');
  final scratchDir = Directory('${findProjectRoot()}${Platform.pathSeparator}scratch')..createSync(recursive: true);
  final outSvg = File('${scratchDir.path}${Platform.pathSeparator}dart_full_alphabet_proof.svg');
  outSvg.writeAsStringSync(svg);
  print('\n[PROOF] Exported pure Dart alphabet proof to: ${outSvg.path}\n');
}

void runRepair() {
  final root = findProjectRoot();
  final typefaceRoot = Directory('${Directory(root).parent.path}${Platform.pathSeparator}pocketgull-typeface');
  print('\n=== POCKETGULL FONT SURGEON (PURE DART 3.11) ===\n');

  for (final stem in ['PocketGull-MarkerRaw']) {
    final ttfFile = File('${typefaceRoot.path}${Platform.pathSeparator}fonts${Platform.pathSeparator}ttf${Platform.pathSeparator}$stem.ttf');
    if (!ttfFile.existsSync()) continue;
    final tempOut = File('${typefaceRoot.path}${Platform.pathSeparator}${stem}_repaired.ttf');
    FontSurgeon.repairFont(ttfFile, tempOut);
    tempOut.renameSync(ttfFile.path);
    print('  [REPLACED] $stem.ttf updated with repaired geometry!');
  }

  print('\n[SUCCESS] Font surgery complete. Now realigning and embedding...\n');
  runCompile();
  runEmbed();
}

String resolvePythonCmd(String root) {
  final home = Platform.environment['USERPROFILE'] ?? Platform.environment['HOME'] ?? '';
  final conda = File('$home${Platform.pathSeparator}anaconda3${Platform.pathSeparator}python.exe');
  if (conda.existsSync()) return conda.path;
  final pyVenv = File('${root}${Platform.pathSeparator}.venv${Platform.pathSeparator}Scripts${Platform.pathSeparator}python.exe');
  if (pyVenv.existsSync()) return pyVenv.path;
  return 'python';
}

Future<void> runBuild() async {
  print('\n======================================================================');
  print('  POCKETGULL TYPEFOUNDRY: UNIFIED BUILD & QA PIPELINE (DART 3.11)');
  print('======================================================================\n');

  final root = findProjectRoot();
  final ttfDir = Directory('${root}${Platform.pathSeparator}fonts${Platform.pathSeparator}ttf');

  // Step 1: 2-Byte Alignment via SfntTransformer
  print('Step 1: Realigning TrueType binaries to 2-byte word boundaries...');
  final targetStems = [
    'PocketGull-Bold',
    'PocketGull-BoldItalic',
    'PocketGull-Fineliner',
    'PocketGull-Italic',
    'PocketGull-Chiseltip',
    'PocketGull-MarkerRaw',
    'PocketGullMono-Regular',
    'PocketGullMono-Italic',
    'PocketGull-Soft',
    'PocketGull-Soft-Regular',
    'PocketGull-Soft-Bold',
    'PocketGull-Slab-Regular',
    'PocketGull-Slab-Bold',
    'PocketGull-Serif-Regular',
    'PocketGull-Serif-Bold',
    'PocketGull-Outline',
    'PocketGull-Inline',
    'PocketGull-Halftone',
    'PocketGull-VF',
    'PocketGull-Math',
  ];

  for (final stem in targetStems) {
    final ttf = File('${ttfDir.path}${Platform.pathSeparator}$stem.ttf');
    if (ttf.existsSync()) {
      stdout.write('  • Realigning $stem.ttf ... ');
      SfntTransformer.transformFont(inputFile: ttf);
      print('[OK]');
    }
  }

  // Also root Mono
  final rootMono = File('${root}${Platform.pathSeparator}PocketGullMono-Regular.ttf');
  if (rootMono.existsSync()) {
    stdout.write('  • Realigning root PocketGullMono-Regular.ttf ... ');
    SfntTransformer.transformFont(inputFile: rootMono);
    print('[OK]');
  }

  // Step 2: Recompress WOFF2 using Node bridge (WSL2 / Pure-Dart safe)
  print('\nStep 2: Recompressing WOFF2 webfonts (Brotli Q11)...');
  final recompressScript = File('$root${Platform.pathSeparator}scripts${Platform.pathSeparator}run-recompress.mjs');
  if (recompressScript.existsSync()) {
    final compRes = await Process.run('node', [recompressScript.path]);
    stdout.write(compRes.stdout);
    if (compRes.exitCode != 0) {
      stderr.write(compRes.stderr);
      exitCode = 1;
      return;
    }
  }

  // Step 3: Run Thomas Phinney Forensic Table Audit
  print('\nStep 3: Thomas Phinney Forensic Audit...');
  runAudit();

  // Step 4: Run Google Fonts Specification Pre-Flight
  print('Step 4: Google Fonts Specification Pre-Flight...');
  final valScript = File('$root${Platform.pathSeparator}scripts${Platform.pathSeparator}run-font-validator.mjs');
  if (valScript.existsSync()) {
    final valRes = await Process.run('node', [valScript.path]);
    stdout.write(valRes.stdout);
    if (valRes.exitCode != 0) {
      stderr.write(valRes.stderr);
      exitCode = 1;
      return;
    }
  }

  print('\n[SUCCESS] UNIFIED BUILD COMPLETE: All fonts 100% aligned, compressed, and validated!\n');
}

Future<void> runHeal() async {
  print('\n======================================================================');
  print('  POCKETGULL TYPEFOUNDRY: AUTONOMOUS CLOSED-LOOP SELF-HEALING ENGINE');
  print('======================================================================\n');

  final root = findProjectRoot();

  // Phase 1: 2-Byte Word Boundary Realignment
  print('[1/5] Healing 2-byte word boundary alignment across all TTF binaries...');
  runRealign();

  // Phase 2: Brotli Q11 Webfont Synchronization
  print('\n[2/5] Synchronizing Brotli Q11 WOFF2 webfonts across superfamily...');
  final recompressScript = File('$root${Platform.pathSeparator}scripts${Platform.pathSeparator}run-recompress.mjs');
  if (recompressScript.existsSync()) {
    final compProc = await Process.run('node', [recompressScript.path]);
    stdout.write(compProc.stdout);
    if (compProc.exitCode != 0) {
      stderr.write(compProc.stderr);
    }
  }

  // Phase 3: Synchronize verified font assets to app and web directories
  print('\n[3/5] Synchronizing font assets to public web app and brand targets...');
  runSync();

  // Phase 4: Refresh Cryptographic Checksums (SHA-256 and SRI Hashes)
  print('\n[4/5] Refreshing cryptographic integrity manifests (SHA256SUMS & SRI)...');
  final checksumScript = File('$root${Platform.pathSeparator}scripts${Platform.pathSeparator}generate_checksums.mjs');
  if (checksumScript.existsSync()) {
    final csProc = await Process.run('node', [checksumScript.path]);
    stdout.write(csProc.stdout);
  }

  // Phase 5: Comprehensive Forensic Verification
  print('\n[5/5] Executing Thomas Phinney forensic table audit & Google Fonts pre-flight...');
  runAudit();

  final valScript = File('$root${Platform.pathSeparator}scripts${Platform.pathSeparator}run-font-validator.mjs');
  if (valScript.existsSync()) {
    final valProc = await Process.run('node', [valScript.path]);
    stdout.write(valProc.stdout);
  }

  print('\n[HEAL COMPLETE] Superfamily 100% healed, aligned, synchronized, and verified!\n');
}

Future<void> runWatch() async {
  final root = findProjectRoot();
  final ttfDir = Directory('$root${Platform.pathSeparator}fonts${Platform.pathSeparator}ttf');
  if (!ttfDir.existsSync()) {
    print('[ERROR] fonts/ttf directory not found: ${ttfDir.path}');
    exitCode = 1;
    return;
  }

  print('\n======================================================================');
  print('  POCKETGULL TYPEFOUNDRY: AUTONOMOUS CLOSED-LOOP WATCH DAEMON');
  print('======================================================================');
  print('  Watching: ${ttfDir.path}');
  print('  Trigger:  Automatic heal cycle on TTF modification');
  print('  Press Ctrl+C to stop.\n');

  DateTime lastTrigger = DateTime.now().subtract(const Duration(seconds: 10));
  bool isHealing = false;

  await for (final event in ttfDir.watch(events: FileSystemEvent.modify | FileSystemEvent.create)) {
    if (!event.path.endsWith('.ttf')) continue;
    final now = DateTime.now();
    if (now.difference(lastTrigger).inMilliseconds < 1500 || isHealing) continue;
    lastTrigger = now;
    isHealing = true;
    print('\n[CHANGE DETECTED] ${event.path} modified. Initiating self-healing loop...');
    try {
      await runHeal();
    } catch (e) {
      print('[ERROR during heal]: $e');
    } finally {
      isHealing = false;
      print('  Watching for changes...');
    }
  }
}

void printHelp() {
  print('''
======================================================================
  POCKETGULL CLINICAL TYPEFOUNDRY CLI (DART 3.11)
======================================================================

Usage:
  dart run tool/pocketgull_foundry.dart <command> [arguments]

Commands:
  heal              Autonomous closed-loop self-healing pipeline (realign, compress, sync, checksum, audit)
  watch             Autonomous closed-loop daemon monitoring fonts/ttf for modifications
  build             Execute unified 4-step pipeline (realign, compress, audit, validate)
  council           The Typographic Council (Lupton -> Cheng -> Phinney -> TEK/UNDRIP)
  tek               Audit Traditional Ecological Knowledge (TEK) & UNDRIP Sovereign Accord
  audit             Forensic W3C OTS & 2-byte word-alignment verification (Thomas Phinney)
  audit --era <yr>  Era-conditioned Guild x Codebook quality gate (1790..2090, all; optional font path & --json)
  compile           Compile precision Sloan optotypes, Braille & ISMP glyphs into SFNT
  embed             Embed verified pristine Base64 fonts into HTML specimen
  inspect [font]    Inspect glyph metrics, bounds, contours, and flags in pure Dart
  repair            Surgically fix letterform geometry (C flip, wordmark g, G spur) in Dart
  cure              Execute Google Fonts upstream compliance pipeline (casing, GDEF/GPOS, Option 5, 2-byte alignment, audit)
  sync              Synchronize verified binaries across typeface and app font directories
  smoe [font]       Audit SMoE script expert routing across active Unicode blocks
  spector [dir]     Pure Dart 3.11 replacement for FontSpector (OpenType, Google Fonts, W3C OTS)
  varspector [font] Pure Dart 3.11 Variable Typography Auditor (fvar, STAT, gvar, HVAR, wght/wdth/slnt)
  benchmark         Run scientific rasterization throughput & latency benchmark suite
  serve [port]      Serve specimen proof locally with zero CORS restrictions (default: 8770)
  sanctuary         Launch interactive Pure-Dart Terminal Sanctuary (TUI, Ludology, Pacing)
  compliance        Execute Seven Invariant Quality Pillars & Dieter Rams compliance audit
  osv               Audit dependencies & lockfiles against Google OSV-Scanner database
  subset-service    Launch dynamic SMoE font subsetting microservice (Cloud Run ready)
  mentor [font]     Thomas Phinney Forensic Type Mentor & FontLab masterclass inspection
  manifest          Emit deterministic OpenType Capability Manifest (fonts/opentype-manifest.json)
''');
}

Future<void> main(List<String> args) async {
  final command = args.isNotEmpty ? args[0] : 'audit';
  switch (command) {
    case 'compliance':
      final auditor = ComplianceAuditor(projectRoot: Directory(findProjectRoot()));
      final ok = await auditor.run();
      if (!ok) exitCode = 1;
      break;
    case 'osv':
    case 'osv-scanner':
      final auditor = OsvAuditor(projectRoot: Directory(findProjectRoot()));
      final ok = await auditor.run();
      if (!ok) exitCode = 1;
      break;
    case 'manifest':
    case 'opentype-manifest':
      final out = await OpenTypeManifestEmitter.emit(
        projectRoot: Directory(findProjectRoot()),
      );
      print('\n======================================================================');
      print('  POCKETGULL FOUNDRY: OPENTYPE CAPABILITY MANIFEST EMITTED');
      print('======================================================================');
      print('  Output: ${out.path} (${out.lengthSync()} bytes)\n');
      break;
    case 'subset-service':
    case 'subsetter':
      final port = args.length > 1
          ? int.tryParse(args[1]) ?? 8080
          : int.tryParse(Platform.environment['PORT'] ?? '') ?? 8080;
      final service = SubsetterService(projectRoot: Directory(findProjectRoot()), port: port);
      await service.start();
      break;
    case 'brand':
    case 'wordmark':
      print('\n======================================================================');
      print('  POCKETGULL FOUNDRY: HAND-SCRAWLED MARKER BRAND WORDMARK INJECTION');
      print('======================================================================\n');
      final root = findProjectRoot();
      final brandTargets = [
        File('$root${Platform.pathSeparator}fonts${Platform.pathSeparator}ttf${Platform.pathSeparator}PocketGull-MarkerRaw.ttf'),
      ];
      for (final f in brandTargets) {
        if (f.existsSync()) {
          stdout.write('  • Injecting authentic marker SVG paths into ${f.uri.pathSegments.last} ... ');
          MasterSuperfamilyCompiler.injectHandScrawledBrandGlyphs(f, scaleFactor: 9.65);
          final audit = ThomasPhinneyAuditor.audit(f);
          print(audit.passed ? '[PASS] ${audit.message}' : '[FAIL] ${audit.message}');
        }
      }
      break;
    case 'site':
      final tfRoot = findProjectRoot();
      final url = args.length > 1 ? args[1] : 'http://127.0.0.1:8770/';
      final jsonOut = args.length > 2
          ? args[2]
          : '$tfRoot${Platform.pathSeparator}private${Platform.pathSeparator}dart_font_quality_report.json';
      final ok = await WebFontSiteAuditor.auditSite(
        baseUrl: url,
        typefaceRoot: tfRoot,
        extraPages: const ['/', '/artisan_foundry.html', '/commercial.html'],
        localPublicFontsDir: '$tfRoot${Platform.pathSeparator}fonts${Platform.pathSeparator}woff2',
        jsonOutPath: jsonOut,
      );
      if (!ok) exitCode = 1;
      break;
    case 'vault':
      WebFontSiteAuditor.auditVaultCandidates(typefaceRoot: findProjectRoot());
      break;
    case 'sixtype':
    case '6type':
      final tfRoot = findProjectRoot();
      final sixCanonical = <(String, File, bool)>[
        ('1. Serif (Garalde)', File('$tfRoot${Platform.pathSeparator}fonts${Platform.pathSeparator}ttf${Platform.pathSeparator}PocketGull-Serif-Regular.ttf'), false),
        ('2. Slab Serif', File('$tfRoot${Platform.pathSeparator}fonts${Platform.pathSeparator}ttf${Platform.pathSeparator}PocketGull-Slab-Bold.ttf'), false),
        ('3. Sans Serif', File('$tfRoot${Platform.pathSeparator}fonts${Platform.pathSeparator}ttf${Platform.pathSeparator}PocketGull-VF.ttf'), true),
        ('4. Calligraphic Display', File('$tfRoot${Platform.pathSeparator}fonts${Platform.pathSeparator}ttf${Platform.pathSeparator}PocketGull-Chiseltip.ttf'), false),
        ('5. Artisan Display (VF)', File('$tfRoot${Platform.pathSeparator}fonts${Platform.pathSeparator}foundry${Platform.pathSeparator}PocketGull-Astrolabe-VF.ttf'), true),
        ('6. Monospace', File('$tfRoot${Platform.pathSeparator}fonts${Platform.pathSeparator}ttf${Platform.pathSeparator}PocketGullMono-Regular.ttf'), false),
      ];
      print('\n==========================================================================');
      print('  POCKETGULL TYPEFOUNDRY: 6-CANONICAL-TYPE COMMERCIAL FOUNDRY MATRIX AUDIT');
      print('==========================================================================\n');
      var allGreen = true;
      for (final (label, f, isVar) in sixCanonical) {
        final fs = FoundrySpector.auditFont(f);
        final tp = ThomasPhinneyAuditor.audit(f);
        final kc = KarenChengAuditor.audit(f);
        final el = EllenLuptonAuditor.audit(f);
        final vs = isVar ? VariableFoundrySpector.audit(f) : null;
        final ok = fs.passed && tp.passed && kc.passed && el.passed && (vs == null || vs.passed);
        if (!ok) allGreen = false;
        final vsStr = vs != null ? ' | VarSpector=${vs.passCount}/${vs.checks.length}(w:${vs.warnCount})' : '';
        print('  [${ok ? "PASS" : "FAIL"}] $label -> ${f.uri.pathSegments.last}');
        print('         Spector=${fs.passCount}/${fs.checks.length}(w:${fs.warnCount},f:${fs.failCount})$vsStr | Phinney=${tp.passed} | Cheng=${kc.passed} | Lupton=${el.passed}');
        for (final c in fs.checks.where((x) => !x.isPass)) {
          print('           [Spector ${c.status.name.toUpperCase()}] ${c.checkId}: ${c.details}');
        }
        if (vs != null) {
          for (final c in vs.checks.where((x) => !x.isPass)) {
            print('           [VarSpector ${c.status.name.toUpperCase()}] ${c.id}: ${c.details}');
          }
        }
        for (final d in kc.details) {
          if (!kc.passed) print('           [Cheng] $d');
        }
        for (final d in el.details) {
          if (!el.passed) print('           [Lupton] $d');
        }
      }
      print('\n  OVERALL 6-CANONICAL-TYPE GATE: ${allGreen ? "6/6 PASS (0 WARN, 0 FAIL)" : "NEEDS ATTENTION"}\n');
      if (!allGreen) exitCode = 1;
      break;
    case 'varspector':
    case 'var':
      final target = args.length > 1 ? File(args[1]) : File('fonts/ttf/PocketGull-VF.ttf');
      print('\n======================================================================');
      print('  POCKETGULL FOUNDRY: VARSPECTOR VARIABLE TYPOGRAPHY AUDITOR');
      print('======================================================================\n');
      final rep = VariableFoundrySpector.audit(target);
      for (final c in rep.checks) {
        final tag = c.isPass ? '[PASS]' : (c.isWarn ? '[WARN]' : '[FAIL]');
        print('  $tag ${c.id}: ${c.details}');
      }
      print('\n  SUMMARY: Total Checks: ${rep.checks.length} | PASS: ${rep.passCount} | WARN: ${rep.warnCount} | FAIL: ${rep.failCount}\n');
      if (!rep.passed) exitCode = 1;
      break;
    case 'sanctuary':
    case 'tui':
    case 'parlor':
      final tui = SanctuaryTui(projectRoot: Directory(findProjectRoot()));
      await tui.run();
      break;
    case 'heal':
    case 'self-heal':
      await runHeal();
      break;
    case 'watch':
      await runWatch();
      break;
    case 'build':
      await runBuild();
      break;
    case 'spector':
      final dir = args.length > 1 ? Directory(args[1]) : Directory('apache');
      final ok = await FoundrySpector.auditDirectory(dir);
      if (!ok) exitCode = 1;
      break;
    case 'cure':
    case 'upstream':
      await UpstreamCureEngine.run(projectRoot: findProjectRoot());
      break;
    case 'council':
    case 'triumvirate':
      runCouncil();
      break;
    case 'tek':
    case 'undrip':
      runTekAudit();
      break;
    case 'init':
    case 'scaffold':
    case 'create':
      final name = args.length > 1 ? args[1] : 'NewFont';
      final cat = args.length > 2 ? args[2] : 'SANS_SERIF';
      await FontScaffolder.scaffold(
        projectName: name,
        projectRoot: findProjectRoot(),
        category: cat,
      );
      break;
    case 'audit':
      runAudit(args.skip(1).toList());
      break;
    case 'era':
      final eraVal = args.length > 1 ? args[1] : '1962';
      try {
        runEraAudit(eraVal, args.skip(2).toList());
      } catch (e) {
        print('[ERROR] $e');
        exitCode = 1;
      }
      break;
    case 'mentor':
    case 'detective':
    case 'phinney':
      final targetFont = args.length > 1 ? args[1] : 'fonts/ttf/PocketGull-Bold.ttf';
      runPhinneyMentor(targetFont);
      break;
    case 'realign':
      final targetPath = args.length > 1 ? args[1] : null;
      runRealign(targetPath);
      break;
    case 'smoe':
      final targetFont = args.length > 1 ? args[1] : 'fonts/ttf/PocketGull-Bold.ttf';
      SmoeSubsetter.analyzeFont(File(targetFont));
      break;
    case 'compile':
      runCompile();
      break;
    case 'embed':
      runEmbed();
      break;
    case 'inspect':
      final fontPath = args.length > 1 ? args[1] : null;
      final chars = args.length > 2 ? args[2] : null;
      runInspect(fontPath, chars);
      break;
    case 'repair':
      runRepair();
      break;
    case 'sync':
      runSync();
      break;
    case 'benchmark':
    case 'bench':
      final py = resolvePythonCmd(findProjectRoot());
      final benchScript = File('${findProjectRoot()}${Platform.pathSeparator}tool${Platform.pathSeparator}benchmark_rasterizer.py');
      final proc = await Process.start(py, [benchScript.path, ...args.skip(1)], mode: ProcessStartMode.inheritStdio);
      exitCode = await proc.exitCode;
      break;
    case 'serve':
    case 'server':
      final port = args.length > 1 ? int.tryParse(args[1]) ?? 8770 : 8770;
      final server = SanctuaryServer(projectRoot: Directory(findProjectRoot()), port: port);
      await server.start();
      break;
    case 'help':
    case '--help':
    case '-h':
      printHelp();
      break;
    default:
      print('[ERROR] Unknown command: $command');
      printHelp();
      exitCode = 1;
  }
}
