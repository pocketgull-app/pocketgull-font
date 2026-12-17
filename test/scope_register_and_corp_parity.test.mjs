import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import test from 'node:test';

import {
  parseUnifiedDiffAddedLines,
  scanTextForBlockedRegister,
} from '../scripts/outbound_register_guard.mjs';
import { evaluateFoundryScopeDiff } from '../scripts/foundry_scope_guard.mjs';

test('Foundry .agents/AGENTS.md and all 4 progressive-disclosure skills exist and are git-tracked', () => {
  const expected = [
    '.agents/AGENTS.md',
    '.agents/skills/codebook/SKILL.md',
    '.agents/skills/opentype-binary-safety/SKILL.md',
    '.agents/skills/ismp-sloan-undrip/SKILL.md',
    '.agents/skills/foundry-release-ssot/SKILL.md',
  ];

  for (const rel of expected) {
    assert.equal(fs.existsSync(rel), true, `${rel} must exist`);
    let ignored = false;
    try {
      execFileSync('git', ['check-ignore', '-q', rel]);
      ignored = true;
    } catch {
      ignored = false;
    }
    assert.equal(ignored, false, `${rel} must NOT be gitignored`);

    if (rel.endsWith('SKILL.md')) {
      const text = fs.readFileSync(rel, 'utf8');
      assert.match(text, /^---\r?\nname:\s+[a-z0-9-]+\r?\ndescription:\s+.+\r?\n---/, `${rel} must carry valid YAML frontmatter`);
    }
  }
});

test('Zero-plaintext SHA-256 Outbound Register Guard detects blocked inflections and masks output', () => {
  const samples = [
    String.fromCharCode(112, 345, 101, 112, 237, 269, 105, 116),
    String.fromCharCode(112, 345, 101, 112, 237, 269, 111, 118, 97, 116),
    String.fromCharCode(112, 345, 101, 112, 237, 269, 101, 110, 253),
    String.fromCharCode(110, 101, 112, 345, 101, 112, 237, 269, 105, 116),
    String.fromCharCode(112, 114, 101, 112, 105, 99, 105, 116),
  ];

  for (const tok of samples) {
    const hits = scanTextForBlockedRegister(`Specimen note: ${tok} kerning`, 'specimen.md');
    assert.equal(hits.length, 1);
    assert.ok(!hits[0].masked.includes(tok.slice(1)), 'Masked diagnostic must never echo full blocked word');
  }

  const clean = scanTextForBlockedRegister('Louise Sloan 5:1 optotype legibility and ISMP slashed zero', 'README.md');
  assert.equal(clean.length, 0);

  const diffHits = parseUnifiedDiffAddedLines([
    'diff --git a/README.md b/README.md',
    '+++ b/README.md',
    '@@ -1,1 +1,2 @@',
    `-${samples[0]} old removed line is ignored`,
    `+added line with ${samples[4]} is caught`,
  ].join('\n'));
  assert.equal(diffHits.length, 1);
});

test('Foundry SCOPE Guard ratchets Risk x Alignment on OpenType/Header/SSOT paths and blocks domain misfires', () => {
  const sampleDiff = [
    'diff --git a/_headers b/_headers',
    '+++ b/_headers',
    '@@ -13,2 +13,3 @@',
    '+  Cross-Origin-Resource-Policy: cross-origin',
    'diff --git a/package.json b/package.json',
    '+++ b/package.json',
    '@@ -1,2 +1,2 @@',
    '+  "version": "4.1.0",',
  ].join('\n');

  const cleanEval = evaluateFoundryScopeDiff(sampleDiff);
  assert.equal(cleanEval.risk, 'HIGH');
  assert.equal(cleanEval.alignment, 'HIGH');
  assert.equal(cleanEval.loopCap, 150);
  assert.ok(cleanEval.stages.includes('Independent'));
  assert.equal(cleanEval.oversightRecord.length, 4);
  assert.equal(cleanEval.misfires.length, 0);

  const misfireEval = evaluateFoundryScopeDiff(sampleDiff, { mode: 'wabi-sabi+duende' });
  assert.ok(misfireEval.misfires.length >= 2, 'Must reject informal literary postures on security/SSOT surfaces');
});

test('Cross-Origin-Resource-Policy: cross-origin parity across _headers and firebase.json for COEP consumers', () => {
  const headersRaw = fs.readFileSync('_headers', 'utf8');
  const firebaseCfg = JSON.parse(fs.readFileSync('firebase.json', 'utf8'));

  // Split _headers into path blocks and assert CORP: cross-origin + ACAO: * on font binaries and embeddable CSS
  const requiredEdgeBlocks = ['/fonts/**', '/*.woff2', '/**/*.woff2', '/*.ttf', '/**/*.ttf', '/fonts.css', '/pocketgull.css', '/css/npm/*'];
  for (const route of requiredEdgeBlocks) {
    const idx = headersRaw.indexOf(`\n${route}\n`);
    assert.ok(idx !== -1, `_headers must define block for ${route}`);
    const nextBlock = headersRaw.indexOf('\n/', idx + route.length + 2);
    const slice = headersRaw.slice(idx, nextBlock === -1 ? headersRaw.length : nextBlock);
    assert.match(slice, /Access-Control-Allow-Origin:\s*\*/, `${route} in _headers must set Access-Control-Allow-Origin: *`);
    assert.match(slice, /Cross-Origin-Resource-Policy:\s*cross-origin/, `${route} in _headers must set Cross-Origin-Resource-Policy: cross-origin`);
  }

  const requiredFirebaseSources = ['fonts/**', '**/*.@(woff2|ttf|otf)', '*.@(woff2|ttf|otf)', 'fonts.css', 'pocketgull.css', 'css/npm/**'];
  for (const src of requiredFirebaseSources) {
    const rule = firebaseCfg.hosting.headers.find((h) => h.source === src);
    assert.ok(rule, `firebase.json must define headers rule for ${src}`);
    const map = new Map(rule.headers.map((h) => [h.key, h.value]));
    assert.equal(map.get('Access-Control-Allow-Origin'), '*', `${src} in firebase.json must allow CORS *`);
    assert.equal(map.get('Cross-Origin-Resource-Policy'), 'cross-origin', `${src} in firebase.json must set CORP cross-origin`);
  }
});

test('Atheris OpenType fuzzer hash-pins brotli for WOFF2 (wOF2) coverage and catches malformed brotli errors', () => {
  const fuzzReqs = fs.readFileSync('requirements-fuzz.txt', 'utf8');
  assert.match(fuzzReqs, /^brotli==\d+\.\d+\.\d+\s*\\/m, 'requirements-fuzz.txt must hash-pin brotli for fontTools.ttLib.woff2');
  const fuzzPy = fs.readFileSync('sources/fuzz_opentype_validator.py', 'utf8');
  assert.ok(fuzzPy.includes('_BROTLI_ERRORS'), 'fuzz_opentype_validator.py must catch malformed WOFF2 brotli.error streams');
  assert.ok(fuzzPy.includes('except ImportError as exc:'), 'fuzz_opentype_validator.py must guard optional local brotli ImportError');
});
