import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

test('Windows Inno Setup Installer: v4.0.1 SSOT version parity, self-contained TTF paths, and institutional attribution', () => {
  const pkg = JSON.parse(fs.readFileSync('package.json', 'utf8'));
  const ssotVersion = pkg.version;

  const issPath = path.join('distribution', 'windows-installer', 'PocketGullFont.iss');
  const rtfPath = path.join('distribution', 'windows-installer', 'assets', 'specimen-info.rtf');
  assert.ok(fs.existsSync(issPath), 'PocketGullFont.iss must exist');
  assert.ok(fs.existsSync(rtfPath), 'specimen-info.rtf must exist');

  const iss = fs.readFileSync(issPath, 'utf8');
  assert.ok(iss.includes(`AppVersion=${ssotVersion}`), `PocketGullFont.iss AppVersion must match ${ssotVersion}`);
  assert.ok(iss.includes(`AppVerName=PocketGull Font ${ssotVersion}`), `PocketGullFont.iss AppVerName must match ${ssotVersion}`);
  assert.ok(iss.includes(`VersionInfoVersion=${ssotVersion}.0`), `PocketGullFont.iss VersionInfoVersion must match ${ssotVersion}.0`);
  assert.ok(iss.includes(`OutputBaseFilename=PocketGull-Font-Setup-v${ssotVersion}`), 'OutputBaseFilename must match SSOT version');
  assert.ok(iss.includes('AppPublisher=The PocketGull Project Authors'));
  assert.ok(iss.includes('ArchitecturesAllowed=x64compatible'));
  assert.ok(iss.includes('ArchitecturesInstallIn64BitMode=x64compatible'));
  assert.ok(!iss.includes('stage_ttf\\'), 'PocketGullFont.iss must reference ..\\..\\fonts\\ttf\\ directly without stage_ttf staging');

  // Verify every font Source entry exists on disk and has a unique FontInstall name
  const fontLineRegex = /^Source:\s*"\.\.\\\.\.\\fonts\\ttf\\([^"]+\.ttf)";\s*DestDir:\s*"\{autofonts\}";\s*FontInstall:\s*"([^"]+)";/gm;
  const seenFiles = new Set();
  const seenFontNames = new Set();
  let match;
  while ((match = fontLineRegex.exec(iss)) !== null) {
    const [, ttfFile, fontInstallName] = match;
    const diskPath = path.join('fonts', 'ttf', ttfFile);
    assert.ok(fs.existsSync(diskPath), `PocketGullFont.iss references missing TTF: ${diskPath}`);
    assert.ok(!seenFiles.has(ttfFile), `Duplicate TTF filename in PocketGullFont.iss: ${ttfFile}`);
    assert.ok(!seenFontNames.has(fontInstallName), `Duplicate FontInstall display name in PocketGullFont.iss: ${fontInstallName}`);
    seenFiles.add(ttfFile);
    seenFontNames.add(fontInstallName);
  }
  assert.ok(seenFiles.size >= 40, `Expected at least 40 unique superfamily TTF cuts in PocketGullFont.iss (got ${seenFiles.size})`);

  const rtf = fs.readFileSync(rtfPath, 'utf8');
  assert.ok(rtf.includes(`(v${ssotVersion})`), `specimen-info.rtf must match v${ssotVersion}`);
});

test('Microsoft WinGet Manifests: v4.0.1 Inno Setup schema, institutional metadata, and zero personal identity leaks', () => {
  const pkg = JSON.parse(fs.readFileSync('package.json', 'utf8'));
  const ssotVersion = pkg.version;
  const wingetDir = path.join('distribution', 'winget', 'PocketGull.Font', ssotVersion);

  const versionYamlPath = path.join(wingetDir, 'PocketGull.Font.yaml');
  const localeYamlPath = path.join(wingetDir, 'PocketGull.Font.locale.en-US.yaml');
  const installerYamlPath = path.join(wingetDir, 'PocketGull.Font.installer.yaml');

  for (const p of [versionYamlPath, localeYamlPath, installerYamlPath]) {
    assert.ok(fs.existsSync(p), `Missing WinGet manifest for ${ssotVersion}: ${p}`);
  }

  const versionYaml = fs.readFileSync(versionYamlPath, 'utf8');
  const localeYaml = fs.readFileSync(localeYamlPath, 'utf8');
  const installerYaml = fs.readFileSync(installerYamlPath, 'utf8');

  assert.ok(
    versionYaml.split(/\r?\n/).some((line) => line.trim() === `PackageVersion: ${ssotVersion}`),
    `WinGet version manifest must declare PackageVersion: ${ssotVersion}`
  );
  assert.match(localeYaml, /^Publisher:\s*The PocketGull Project Authors\s*$/m);
  assert.match(installerYaml, /^InstallerType:\s*inno\s*$/m, 'WinGet manifest must use Inno Setup (InstallerType: inno)');
  assert.ok(
    installerYaml.includes(`https://github.com/pocketgull-app/pocketgull-font/releases/download/v${ssotVersion}/PocketGull-Font-Setup-v${ssotVersion}.exe`),
    'WinGet InstallerUrl must target exact SSOT release tag'
  );
  assert.ok(
    installerYaml.includes("ProductCode: '{8D692F2F-D44B-451D-A62F-E95528567C5F}_is1'"),
    'WinGet ProductCode must match Inno Setup AppId_is1'
  );
  assert.match(
    installerYaml,
    /^  InstallerSha256:\s*[A-F0-9]{64}\s*$/m,
    'WinGet InstallerSha256 must be a valid 64-char uppercase SHA-256 digest'
  );
  assert.ok(
    !installerYaml.includes('0000000000000000000000000000000000000000000000000000000000000000'),
    'WinGet InstallerSha256 must not be an all-zero placeholder'
  );

  const identityLeakPattern = /\bphil(?:lip)?\s+gear\b|philgear@|\bgeararts\b|philgear\.(?:dev|biz)/i;
  for (const content of [versionYaml, localeYaml, installerYaml]) {
    assert.doesNotMatch(content, identityLeakPattern, 'WinGet manifests must use institutional attribution');
  }
});
