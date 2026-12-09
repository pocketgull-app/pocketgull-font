import test from 'node:test';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { inspectSfntBuffer } from '../scripts/scan-font-security.mjs';

function parseSfntTables(buf) {
  assert.equal(buf.readUInt32BE(0), 0x00010000, 'SFNT signature must be TrueType 0x00010000');
  const numTables = buf.readUInt16BE(4);
  const tables = {};
  for (let i = 0; i < numTables; i++) {
    const entry = 12 + i * 16;
    const tag = buf.subarray(entry, entry + 4).toString('ascii');
    const offset = buf.readUInt32BE(entry + 8);
    const length = buf.readUInt32BE(entry + 12);
    tables[tag] = buf.subarray(offset, offset + length);
  }
  return tables;
}

function parseGsubFeatures(gsubBuf) {
  const featListOff = gsubBuf.readUInt16BE(6);
  const featCount = gsubBuf.readUInt16BE(featListOff);
  const records = [];
  for (let i = 0; i < featCount; i++) {
    const recOff = featListOff + 2 + i * 6;
    const tag = gsubBuf.subarray(recOff, recOff + 4).toString('ascii');
    const featOff = featListOff + gsubBuf.readUInt16BE(recOff + 4);
    const featParamsOff = gsubBuf.readUInt16BE(featOff);
    const lookupCount = gsubBuf.readUInt16BE(featOff + 2);
    const lookups = [];
    for (let k = 0; k < lookupCount; k++) {
      lookups.push(gsubBuf.readUInt16BE(featOff + 4 + k * 2));
    }
    records.push({ tag, hasFeatureParams: featParamsOff !== 0, lookups });
  }
  return records;
}

test('VF OpenType Architecture: 16-axis fvar, avar, HVAR, zero-CLS MVAR, and multi-script BASE v1.0', () => {
  const vfPath = path.join('fonts', 'ttf', 'PocketGull-VF.ttf');
  assert.ok(fs.existsSync(vfPath), 'PocketGull-VF.ttf must exist');
  const buf = fs.readFileSync(vfPath);
  assert.equal(buf.length % 2, 0, 'PocketGull-VF.ttf must be 2-byte word-aligned');

  const tables = parseSfntTables(buf);
  for (const reqTag of ['fvar', 'avar', 'gvar', 'HVAR', 'MVAR', 'BASE', 'STAT', 'GSUB', 'GPOS', 'GDEF']) {
    assert.ok(tables[reqTag], `PocketGull-VF.ttf must contain OpenType table '${reqTag}'`);
  }

  // 1. Verify all 16 fvar axes
  const fvar = tables.fvar;
  const axesOff = fvar.readUInt16BE(4);
  const axisCount = fvar.readUInt16BE(8);
  const axisSize = fvar.readUInt16BE(10);
  const axisTags = [];
  for (let a = 0; a < axisCount; a++) {
    const off = axesOff + a * axisSize;
    axisTags.push(fvar.subarray(off, off + 4).toString('ascii'));
  }
  assert.deepEqual(
    axisTags,
    ['wght', 'wdth', 'slnt', 'opsz', 'SOFT', 'THRM', 'APTR', 'SMRN', 'HLNG', 'BION', 'GRAV', 'BOUM', 'CHIS', 'NUQT', 'INUK', 'BRLS'],
    'PocketGull-VF.ttf must preserve all 16 clinical, cognitive, and sovereign axes'
  );

  // 2. Verify MVAR v1.0 sorted ValueRecords and 0-CLS external line-box lock
  const mvar = tables.MVAR;
  assert.equal(mvar.readUInt32BE(0), 0x00010000, 'MVAR version must be 1.0');
  const valRecSize = mvar.readUInt16BE(6);
  const valRecCount = mvar.readUInt16BE(8);
  const mvarTags = [];
  for (let i = 0; i < valRecCount; i++) {
    const off = 12 + i * valRecSize;
    mvarTags.push(mvar.subarray(off, off + 4).toString('ascii'));
  }
  assert.deepEqual(mvarTags, [...mvarTags].sort(), 'MVAR ValueRecord tags must be strictly sorted');
  assert.ok(mvarTags.includes('xhgt') && mvarTags.includes('strs'), 'MVAR must interpolate xhgt and strs');
  for (const clsRiskTag of ['hasc', 'hdsc', 'hlgp']) {
    assert.ok(!mvarTags.includes(clsRiskTag), `MVAR must lock external line-box metric '${clsRiskTag}' for 0.00 CLS`);
  }

  // 3. Verify BASE v1.0 HorizAxis baselines & multi-script MinMax non-clipping bounds
  const base = tables.BASE;
  assert.equal(base.readUInt32BE(0), 0x00010000, 'BASE version must be 1.0');
  const horizOff = base.readUInt16BE(4);
  assert.ok(horizOff > 0, 'BASE must define HorizAxis');
  const btlOff = horizOff + base.readUInt16BE(horizOff);
  const bslOff = horizOff + base.readUInt16BE(horizOff + 2);

  const baseTagCount = base.readUInt16BE(btlOff);
  const baseTags = [];
  for (let i = 0; i < baseTagCount; i++) {
    baseTags.push(base.subarray(btlOff + 2 + i * 4, btlOff + 6 + i * 4).toString('ascii'));
  }
  assert.deepEqual(baseTags, ['hang', 'ideo', 'math', 'romn'], 'BASE HorizAxis must declare sorted hang/ideo/math/romn tags');

  const scriptCount = base.readUInt16BE(bslOff);
  const scriptTags = [];
  for (let i = 0; i < scriptCount; i++) {
    const recOff = bslOff + 2 + i * 6;
    const stag = base.subarray(recOff, recOff + 4).toString('ascii');
    scriptTags.push(stag);
    const bsOff = bslOff + base.readUInt16BE(recOff + 4);
    const minMaxRel = base.readUInt16BE(bsOff + 2);
    assert.ok(minMaxRel > 0, `BASE script '${stag}' must declare DefaultMinMax`);
    const mmOff = bsOff + minMaxRel;
    const minCoordOff = mmOff + base.readUInt16BE(mmOff);
    const maxCoordOff = mmOff + base.readUInt16BE(mmOff + 2);
    assert.equal(base.readInt16BE(minCoordOff + 2), -293, `BASE '${stag}' MinCoord must match sTypoDescender (-293)`);
    assert.equal(base.readInt16BE(maxCoordOff + 2), 1069, `BASE '${stag}' MaxCoord must match sTypoAscender (1069)`);
  }
  assert.deepEqual(scriptTags, [...scriptTags].sort(), 'BASE ScriptRecords must be sorted alphabetically');
  for (const s of ['DFLT', 'arab', 'brai', 'cans', 'dev2', 'dupl', 'hani', 'latn']) {
    assert.ok(scriptTags.includes(s), `BASE must coordinate cross-script baseline for '${s}'`);
  }
});

test('VF GSUB Feature Pipeline: calt, tnum, zero, ss01, and ss02 lookup composition order', () => {
  for (const vfName of ['PocketGull-VF.ttf', 'PocketGull-Serif-VF.ttf']) {
    const buf = fs.readFileSync(path.join('fonts', 'ttf', vfName));
    const tables = parseSfntTables(buf);
    const features = parseGsubFeatures(tables.GSUB);
    const tags = features.map((f) => f.tag);

    assert.deepEqual(tags, [...tags].sort(), `${vfName}: GSUB FeatureRecords must be sorted alphabetically`);
    for (const req of ['calt', 'liga', 'ss01', 'ss02', 'tnum', 'zero']) {
      assert.ok(tags.includes(req), `${vfName}: GSUB must include '${req}'`);
    }

    const byTag = Object.fromEntries(features.map((f) => [f.tag, f]));
    assert.equal(byTag.ss01.hasFeatureParams, true, `${vfName}: ss01 must carry FeatureParamsStylisticSet UI label`);
    assert.ok(byTag.ss01.lookups.length >= 1, `${vfName}: ss01 must reference active Spore Trap lookup`);

    // Critical composition invariant: zero & calt must execute BEFORE tnum so calt+tnum yields tabular slashed zero
    const maxZeroLkp = Math.max(...byTag.zero.lookups);
    const maxCaltLkp = Math.max(...byTag.calt.lookups);
    const minTnumLkp = Math.min(...byTag.tnum.lookups);
    assert.ok(
      maxZeroLkp < minTnumLkp,
      `${vfName}: 'zero' lookup (${maxZeroLkp}) must precede 'tnum' lookup (${minTnumLkp})`
    );
    assert.ok(
      maxCaltLkp < minTnumLkp,
      `${vfName}: 'calt' lookup (${maxCaltLkp}) must precede 'tnum' lookup (${minTnumLkp}) for tabular slashed-zero composition`
    );
  }
});

test('W3C Subresource Integrity (SRI SHA-384) & SHA-256 Manifest Parity across all production font binaries', () => {
  const sriPath = path.join('fonts', 'sri-hashes.json');
  const shaPath = path.join('fonts', 'SHA256SUMS');
  assert.ok(fs.existsSync(sriPath), 'fonts/sri-hashes.json must exist');
  assert.ok(fs.existsSync(shaPath), 'fonts/SHA256SUMS must exist');

  const sriManifest = JSON.parse(fs.readFileSync(sriPath, 'utf8'));
  const shaLines = new Map(
    fs
      .readFileSync(shaPath, 'utf8')
      .trim()
      .split(/\r?\n/)
      .map((line) => {
        const [hash, rel] = line.trim().split(/\s+/);
        return [rel, hash];
      })
  );

  let verifiedCount = 0;
  for (const subDir of ['fonts/ttf', 'fonts/woff2']) {
    const entries = fs.readdirSync(subDir).sort();
    for (const file of entries) {
      const fullPath = path.join(subDir, file);
      const stat = fs.statSync(fullPath);
      if (!stat.isFile()) continue;

      const relKey = `${subDir}/${file}`;
      const data = fs.readFileSync(fullPath);
      const actualSha256 = crypto.createHash('sha256').update(data).digest('hex');
      const actualSri = `sha384-${crypto.createHash('sha384').update(data).digest('base64')}`;

      assert.ok(sriManifest[relKey], `Missing W3C SRI entry for ${relKey}`);
      assert.equal(sriManifest[relKey].size, stat.size, `Size mismatch in sri-hashes.json for ${relKey}`);
      assert.equal(sriManifest[relKey].sha256, actualSha256, `SHA-256 mismatch in sri-hashes.json for ${relKey}`);
      assert.equal(sriManifest[relKey].sri, actualSri, `W3C SHA-384 SRI mismatch in sri-hashes.json for ${relKey}`);
      assert.equal(shaLines.get(relKey), actualSha256, `SHA256SUMS mismatch for ${relKey}`);
      verifiedCount++;
    }
  }
  assert.ok(verifiedCount >= 80, `Expected >= 80 verified TTF/WOFF2 binaries, verified ${verifiedCount}`);
});

test('WebAssembly Shaper Isolation & 2-Byte Word Alignment across all 41 superfamily TTF cuts', () => {
  // 1. Validate all 41 production TTF binaries
  const ttfDir = path.join('fonts', 'ttf');
  const ttfFiles = fs.readdirSync(ttfDir).filter((f) => f.endsWith('.ttf')).sort();
  assert.ok(ttfFiles.length >= 41, `Expected >= 41 superfamily TTF cuts, found ${ttfFiles.length}`);

  for (const fname of ttfFiles) {
    const buf = fs.readFileSync(path.join(ttfDir, fname));
    const report = inspectSfntBuffer(buf, fname);
    assert.equal(report.valid, true, `${fname} failed SFNT binary security audit`);
    assert.equal(report.hasWasmShaper, false, `${fname} must never embed a HarfBuzz WebAssembly ('Wasm') shaper table`);
    assert.equal(report.hasActiveBytecodeVm, false, `${fname} must contain 0 active TrueType VM bytecode`);
    assert.equal(report.oddLocaOffsets, 0, `${fname} must satisfy 2-byte word alignment (loca[i] % 2 === 0)`);
    assert.equal(report.flagMaskViolations, 0, `${fname} must clear reserved bits 6 & 7 ((flag & 0xC0) === 0)`);
    assert.equal(report.fsType, 0x0000, `${fname} must declare SIL OFL 1.1 installable embedding (fsType === 0)`);
  }

  // 2. Prove WebAssembly.validate() recognizes a real Wasm module that inspectSfntBuffer deterministically blocks inside SFNT
  const minimalWasmModule = Buffer.from([0x00, 0x61, 0x73, 0x6d, 0x01, 0x00, 0x00, 0x00]);
  assert.equal(WebAssembly.validate(minimalWasmModule), true, 'Control payload must be a valid W3C WebAssembly binary module');

  const sfntWithValidWasm = Buffer.alloc(36, 0);
  sfntWithValidWasm.writeUInt32BE(0x00010000, 0);
  sfntWithValidWasm.writeUInt16BE(1, 4);
  sfntWithValidWasm.write('Wasm', 12, 'ascii');
  sfntWithValidWasm.writeUInt32BE(28, 20);
  sfntWithValidWasm.writeUInt32BE(minimalWasmModule.length, 24);
  minimalWasmModule.copy(sfntWithValidWasm, 28);

  const blocked = inspectSfntBuffer(sfntWithValidWasm, 'embedded-wasm-shaper.ttf');
  assert.equal(blocked.hasWasmShaper, true, 'Scanner must detect embedded W3C WebAssembly module inside SFNT');
  assert.equal(blocked.valid, false, 'Scanner must reject any font carrying an embedded WebAssembly shaper');
});

test('Interactive VF OpenType UI: CSP-clean controller, 4-pill feature bar, and zero innerHTML', () => {
  const indexHtml = fs.readFileSync(path.join('index.html'), 'utf8');
  const fontsCss = fs.readFileSync(path.join('fonts.css'), 'utf8');
  const ctrlJsPath = path.join('js', 'vf_opentype_controls.js');
  assert.ok(fs.existsSync(ctrlJsPath), 'js/vf_opentype_controls.js must exist');
  const ctrlJs = fs.readFileSync(ctrlJsPath, 'utf8');

  assert.match(indexHtml, /<script\s+src="js\/vf_opentype_controls\.js\?v=4\.0\.\d+"\s+defer><\/script>/, 'index.html must load js/vf_opentype_controls.js?v=4.0.x with cache-busting query string');
  for (const btnId of ['vfFeatCalt', 'vfFeatTnum', 'vfFeatSs01', 'vfFeatBase', 'vf-feature-readout']) {
    assert.ok(indexHtml.includes(`id="${btnId}"`), `index.html must include #${btnId}`);
  }
  assert.match(fontsCss, /\.pg-base-guides-active\s*\{/, 'fonts.css must define .pg-base-guides-active baseline overlay');
  assert.match(fontsCss, /@media\s+print\s*\{[\s\S]*--pg-thrm:\s*0\.85/, 'fonts.css @media print must engage 203 DPI thermal bleed pre-compensation');
  assert.match(fontsCss, /\.pg-thermal-203dpi/, 'fonts.css must provide explicit .pg-thermal-203dpi clinical wristband class');
  assert.ok(!ctrlJs.includes('innerHTML'), 'js/vf_opentype_controls.js must use textContent/DOM APIs only (zero innerHTML)');
});

