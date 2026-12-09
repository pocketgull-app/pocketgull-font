import test from 'node:test';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

function sha256File(filePath) {
  const hash = crypto.createHash('sha256');
  hash.update(fs.readFileSync(filePath));
  return hash.digest('hex');
}

test('Apple Swift Package: Package.swift, SwiftUI clinical modifiers, 16-axis VF, and TTF provenance', () => {
  const pkgJson = JSON.parse(fs.readFileSync('package.json', 'utf8'));
  const ssotVersion = pkgJson.version;

  const swiftRoot = path.join('distribution', 'apple', 'swift');
  const packageSwiftPath = path.join(swiftRoot, 'Package.swift');
  const coreRegPath = path.join(swiftRoot, 'Sources', 'PocketGullClinicalCore', 'PocketGullCoreRegistry.swift');
  const swiftUIPath = path.join(swiftRoot, 'Sources', 'PocketGullClinicalCore', 'PocketGullSwiftUI.swift');
  const vfSwiftPath = path.join(swiftRoot, 'Sources', 'PocketGullFont', 'PocketGullFont.swift');
  const coreTextTestsPath = path.join(swiftRoot, 'Tests', 'PocketGullFontTests', 'PocketGullCoreTextTests.swift');

  for (const p of [packageSwiftPath, coreRegPath, swiftUIPath, vfSwiftPath, coreTextTestsPath]) {
    assert.ok(fs.existsSync(p), `Missing Apple Swift Package file: ${p}`);
  }

  const pkgSwift = fs.readFileSync(packageSwiftPath, 'utf8');
  assert.match(pkgSwift, /name:\s*"PocketGullFont"/);
  assert.match(pkgSwift, /name:\s*"PocketGullClinicalCore"/);
  assert.match(pkgSwift, /dependencies:\s*\[\]/, 'Swift Package must have zero external dependencies');
  for (const platform of ['.iOS(.v15)', '.macOS(.v12)', '.watchOS(.v8)', '.tvOS(.v15)', '.visionOS(.v1)']) {
    assert.ok(pkgSwift.includes(platform), `Package.swift must declare platform ${platform}`);
  }

  const coreReg = fs.readFileSync(coreRegPath, 'utf8');
  assert.match(coreReg, /CTFontManagerRegisterFontsForURL/);
  assert.match(coreReg, /CTFontManagerRegisterGraphicsFont/);
  assert.match(coreReg, /kCTFontOpenTypeFeatureTag/);
  for (const psName of ['PocketGull-Regular', 'PocketGull-Bold', 'PocketGull-Micro', 'PocketGullMono-Regular']) {
    assert.ok(coreReg.includes(`"${psName}"`), `Core registry must reference verified PostScript name ${psName}`);
  }

  const swiftUI = fs.readFileSync(swiftUIPath, 'utf8');
  assert.match(swiftUI, /@ScaledMetric/);
  assert.match(swiftUI, /func pocketGullClinical\(/);
  assert.match(swiftUI, /func pocketGullTelemetry\(/);
  assert.match(swiftUI, /func pocketGullPediatric\(/);
  assert.match(swiftUI, /enum PocketGullUnicodeGuard/);
  assert.match(swiftUI, /includeBiDiIsolates:\s*Bool\s*=\s*false/, 'PocketGullUnicodeGuard must preserve Arabic/Hebrew BiDi isolates by default');
  assert.match(swiftUI, /Barcode\s*\n\s*\/\/\/\s*>\s*Medication Administration \(BCMA\)/, 'SwiftUI clinical modifier DocC must explicitly state non-SaMD / BCMA boundary');

  const vfSwift = fs.readFileSync(vfSwiftPath, 'utf8');
  assert.ok(
    vfSwift.includes(`version = "${ssotVersion}"`),
    `PocketGullFont.version must match SSOT package.json version (${ssotVersion})`
  );
  const expectedAxes = [
    'wght', 'wdth', 'slnt', 'opsz', 'SOFT', 'THRM', 'APTR', 'SMRN',
    'HLNG', 'BION', 'GRAV', 'BOUM', 'CHIS', 'NUQT', 'INUK', 'BRLS',
  ];
  for (const axis of expectedAxes) {
    assert.ok(vfSwift.includes(`"${axis}"`), `PocketGullFont.swift must expose fvar axis ${axis}`);
  }

  // Provenance check: when staged locally via build_apple_bundle.py, Swift TTF resources must match fonts/ttf/ byte-for-byte
  const resourceMap = [
    ['PocketGull-Regular.ttf', path.join(swiftRoot, 'Sources', 'PocketGullClinicalCore', 'Resources', 'PocketGull-Regular.ttf')],
    ['PocketGull-Bold.ttf', path.join(swiftRoot, 'Sources', 'PocketGullClinicalCore', 'Resources', 'PocketGull-Bold.ttf')],
    ['PocketGull-Micro.ttf', path.join(swiftRoot, 'Sources', 'PocketGullClinicalCore', 'Resources', 'PocketGull-Micro.ttf')],
    ['PocketGullMono-Regular.ttf', path.join(swiftRoot, 'Sources', 'PocketGullClinicalCore', 'Resources', 'PocketGullMono-Regular.ttf')],
    ['PocketGull-VF.ttf', path.join(swiftRoot, 'Sources', 'PocketGullFont', 'Resources', 'PocketGull-VF.ttf')],
  ];
  for (const [srcName, dstPath] of resourceMap) {
    const canonPath = path.join('fonts', 'ttf', srcName);
    assert.ok(fs.existsSync(canonPath), `Missing authoritative font: ${canonPath}`);
    if (fs.existsSync(dstPath)) {
      const srcHash = sha256File(canonPath);
      const dstHash = sha256File(dstPath);
      assert.equal(dstHash, srcHash, `SHA-256 mismatch between fonts/ttf/${srcName} and ${dstPath}`);
    }
  }
});

test('Apple Configuration Profile: apple-bundle-manifest.json and staged PocketGull.mobileconfig integrity', () => {
  const pkgJson = JSON.parse(fs.readFileSync('package.json', 'utf8'));
  const ssotVersion = pkgJson.version;

  const mobileconfigPath = path.join('distribution', 'apple', 'PocketGull.mobileconfig');
  const manifestPath = path.join('distribution', 'apple', 'apple-bundle-manifest.json');
  assert.ok(fs.existsSync(manifestPath), 'apple-bundle-manifest.json must exist');

  const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
  assert.equal(manifest.packageVersion, ssotVersion, 'Apple bundle manifest version must match package.json');
  assert.equal(manifest.license, 'OFL-1.1');
  assert.equal(manifest.zeroReservedFontNames, true);
  assert.equal(manifest.fonts.length, 5, 'Apple manifest must track all 5 bundled cuts');

  // Always verify manifest SHA-256 against authoritative fonts/ttf/ even on fresh CI checkouts
  for (const entry of manifest.fonts) {
    const canonPath = path.join('fonts', 'ttf', entry.file);
    assert.ok(fs.existsSync(canonPath), `Missing canonical font ${canonPath}`);
    assert.equal(sha256File(canonPath), entry.sha256, `Manifest SHA-256 drift for ${entry.file}`);
  }

  const profileEntry = manifest.profiles.find((p) => p.path === 'distribution/apple/PocketGull.mobileconfig');
  assert.ok(profileEntry, 'Manifest must record PocketGull.mobileconfig');

  // When generated locally via build_apple_bundle.py, verify exact XML plist & SHA-256
  if (fs.existsSync(mobileconfigPath)) {
    assert.equal(
      sha256File(mobileconfigPath),
      profileEntry.sha256,
      'PocketGull.mobileconfig SHA-256 must match apple-bundle-manifest.json'
    );
    const xmlText = fs.readFileSync(mobileconfigPath, 'utf8');
    assert.ok(xmlText.startsWith('<?xml version="1.0" encoding="UTF-8"?>'), 'mobileconfig must start with valid XML declaration');
    assert.ok(xmlText.includes('<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"'), 'mobileconfig must declare Apple plist DTD');
    assert.ok(xmlText.includes('<string>Configuration</string>'), 'mobileconfig root PayloadType must be Configuration');
    assert.ok(xmlText.includes(`<string>app.pocketgull.font.profile.clinical.v${ssotVersion}</string>`), 'mobileconfig PayloadIdentifier must match SemVer');

    const fontPayloadCount = xmlText.split('<string>com.apple.font</string>').length - 1;
    assert.equal(fontPayloadCount, 4, 'PocketGull.mobileconfig must embed exactly 4 com.apple.font payloads (Regular, Bold, Micro, Mono)');
  }
});

test('Apple Documentation: Technical Brief (non-SaMD) & CoreText Verification Spec integrity', () => {
  const briefPath = path.join('distribution', 'apple', 'APPLE_ACCESSIBILITY_AND_HEALTH_BRIEF.md');
  const specPath = path.join('distribution', 'apple', 'CORETEXT_XCODE_VERIFICATION_SPEC.md');
  assert.ok(fs.existsSync(briefPath), 'Apple Accessibility & Health Brief must exist');
  assert.ok(fs.existsSync(specPath), 'CoreText & Xcode Verification Spec must exist');

  const brief = fs.readFileSync(briefPath, 'utf8');
  assert.match(brief, /Not a Medical Device \(SaMD\)/, 'Brief must preserve Negative Space Invariant #1 (non-SaMD)');
  assert.match(brief, /Not an Automated ASL Translator/, 'Brief must preserve Negative Space Invariant #2');
  assert.match(brief, /Zero Telemetry \/ Zero PHI Egress/, 'Brief must preserve Negative Space Invariant #4');
  assert.match(brief, /SIL Open Font License 1\.1 \(Zero Reserved Font Names\)/);
  assert.match(brief, /ISO\/TR 11548/);
  assert.match(brief, /UNDRIP/);

  const spec = fs.readFileSync(specPath, 'utf8');
  assert.match(spec, /kCTFontOpenTypeFeatureTag/);
  assert.match(spec, /PocketGull-VF\.ttf/);
  assert.match(spec, /Default_Ignorable/);
  assert.match(spec, /uni202E\.guard/);
  assert.match(spec, /coretext_opentype_polish\.py/);
  assert.match(spec, /0x77676874/, 'CoreText spec must document wght FourCC');
});

test('OpenType 1.9 & CoreText Superfamily Invariant: all 41 cuts expose meta table, OS/2 Braille/Syllabics/Cherokee bits & aligned PANOSE', () => {
  const ttfDir = path.join('fonts', 'ttf');
  const companionCuts = new Set(['PocketGull-Design.ttf', 'PocketGull-Icons.ttf']);
  const cuts = fs.readdirSync(ttfDir).filter((f) => f.endsWith('.ttf') && !companionCuts.has(f)).sort();
  assert.equal(cuts.length, 41, 'Expected all 41 production TTF binaries in fonts/ttf/');

  for (const fn of cuts) {
    const buf = fs.readFileSync(path.join(ttfDir, fn));
    assert.equal(buf.length % 2, 0, `${fn} must be 2-byte aligned`);
    const numTables = buf.readUInt16BE(4);
    const tables = {};
    for (let i = 0; i < numTables; i++) {
      const off = 12 + i * 16;
      const tag = buf.subarray(off, off + 4).toString('ascii');
      tables[tag] = buf.subarray(buf.readUInt32BE(off + 8), buf.readUInt32BE(off + 8) + buf.readUInt32BE(off + 12));
    }

    // 1. Apple CoreText `meta` table with dlng/slng/Brai
    assert.ok(tables.meta, `${fn} must include Apple/OpenType 'meta' table`);
    const metaAscii = tables.meta.toString('latin1');
    assert.ok(metaAscii.includes('dlng') && metaAscii.includes('slng') && metaAscii.includes('Brai'), `${fn} meta table must advertise dlng, slng, and Brai`);

    // 2. OS/2 ulUnicodeRange3 bits: Ethiopic (75 -> bit 11), Cherokee (76 -> bit 12),
    //    Unified Canadian Aboriginal Syllabics (77 -> bit 13), Braille Patterns (82 -> bit 18)
    assert.ok(tables['OS/2'], `${fn} must include OS/2 table`);
    const ulUni2 = tables['OS/2'].readUInt32BE(46);
    const ulUni3 = tables['OS/2'].readUInt32BE(50);
    assert.ok((ulUni2 & (1 << 25)) !== 0, `${fn} OS/2 must keep PUA bit 57 set`);
    assert.ok((ulUni3 & (1 << 11)) !== 0, `${fn} OS/2 must set Ethiopic bit 75`);
    assert.ok((ulUni3 & (1 << 12)) !== 0, `${fn} OS/2 must set Cherokee bit 76`);
    assert.ok((ulUni3 & (1 << 13)) !== 0, `${fn} OS/2 must set Unified Canadian Aboriginal Syllabics bit 77`);
    assert.ok((ulUni3 & (1 << 18)) !== 0, `${fn} OS/2 must set Braille Patterns bit 82`);

    // 3. Bold / SemiBold PANOSE bWeight alignment (never Book=5 when usWeightClass >= 600)
    const usWeightClass = tables['OS/2'].readUInt16BE(4);
    const panoseWeight = tables['OS/2'].readUInt8(34);
    if (usWeightClass >= 700) {
      assert.ok(panoseWeight >= 8, `${fn} (usWeightClass=${usWeightClass}) must not have Book panose.bWeight=${panoseWeight}`);
    } else if (usWeightClass === 600) {
      assert.ok(panoseWeight >= 7, `${fn} (usWeightClass=600) must have panose.bWeight >= 7 (got ${panoseWeight})`);
    }
  }
});
