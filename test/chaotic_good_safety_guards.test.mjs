import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { inspectSfntBuffer } from '../scripts/scan-font-security.mjs';

test('pocketgull.css avoids bare global form-control !important hijack and exposes opt-in presets', () => {
  const css = fs.readFileSync('pocketgull.css', 'utf8');

  // Ensure the bare global element hijack is removed
  assert.ok(
    !/^\s*button,\s*input,\s*optgroup,\s*select,\s*textarea,/m.test(css),
    'pocketgull.css must NOT apply bare global styles to button, input, optgroup, select, textarea'
  );
  assert.match(
    css,
    /\.pg-controls button,\s*\.pg-controls input/,
    'pocketgull.css must scope generic form-control styles under .pg-controls'
  );
  assert.match(
    css,
    /\.pocketgull-ui button,\s*\.pocketgull-ui input/,
    'pocketgull.css must scope generic form-control styles under .pocketgull-ui'
  );

  // Backward-compatible legacy class + honest scotopic low-glare aliases
  assert.match(css, /\.font-pocketgull-670nm-pbm\b/, 'pocketgull.css must retain .font-pocketgull-670nm-pbm for backward compatibility');
  assert.match(css, /\.font-pocketgull-scotopic-red\b/, 'pocketgull.css must provide honest .font-pocketgull-scotopic-red alias');
  assert.match(css, /\.font-pocketgull-night-red\b/, 'pocketgull.css must provide honest .font-pocketgull-night-red alias');

  // Opt-in Chaotic Good preset (ISMP disambiguation + warm Philocardia heart tittles)
  assert.match(css, /\.pg-chaotic-good\b/, 'pocketgull.css must define opt-in .pg-chaotic-good preset');
  assert.match(css, /\.pocketgull-guardian\b/, 'pocketgull.css must define opt-in .pocketgull-guardian alias');
});

test('Kinetic Laboratory is silent by default with accessible opt-in audio toggle', () => {
  const js = fs.readFileSync(path.join('js', 'kinetic_lab.js'), 'utf8');
  const html = fs.readFileSync('kinetic_laboratory.html', 'utf8');

  assert.match(js, /\baudioEnabled:\s*false\b/, 'js/kinetic_lab.js must default audioEnabled to false (silent by default)');
  assert.match(js, /muteBtn\.setAttribute\('aria-pressed',\s*String\(state\.audioEnabled\)\)/, 'js/kinetic_lab.js must update aria-pressed on audio toggle');

  assert.match(
    html,
    /<button[^>]*id="btnAudioMute"[^>]*aria-pressed="false"[^>]*>[\s\S]*?Audio:\s*OFF[\s\S]*?<\/button>/,
    'kinetic_laboratory.html #btnAudioMute must initialize with aria-pressed="false" and Audio: OFF'
  );
});

test('Core production binaries contain zero bytecode VM and zero Wasm shaper tables', () => {
  const coreCuts = [
    'PocketGull-Regular.ttf',
    'PocketGull-VF.ttf',
    'PocketGullMono-Regular.ttf',
    'PocketGull-Algo.ttf',
  ];

  for (const fname of coreCuts) {
    const fpath = path.join('fonts', 'ttf', fname);
    assert.ok(fs.existsSync(fpath), `${fpath} must exist`);
    const report = inspectSfntBuffer(fs.readFileSync(fpath), fname);
    assert.equal(report.valid, true, `${fname} must pass SFNT binary safety check`);
    assert.equal(report.hasActiveBytecodeVm, false, `${fname} must have 0 active bytecode VM bytes`);
    assert.equal(report.hasWasmShaper, false, `${fname} must not contain a HarfBuzz Wasm shaper table`);
  }
});

test('CI validate.yml and PR template wire SCOPE triage, Unicode security scan, VF QA, and $GITHUB_STEP_SUMMARY', () => {
  const yml = fs.readFileSync(path.join('.github', 'workflows', 'validate.yml'), 'utf8');
  assert.match(yml, /fetch-depth:\s*2/, 'validate.yml checkout must fetch-depth: 2 for scope:triage HEAD~1 diff');
  assert.match(yml, /npm run scope:triage -- --base HEAD~1/, 'validate.yml must run scope:triage');
  assert.match(yml, /node scripts\/scan-font-security\.mjs/, 'validate.yml must run scan-font-security.mjs');
  assert.match(
    yml,
    /python scripts\/vf_qa_regression_pipeline\.py --skip-raster --json vf-qa-report\.json --markdown vf-qa-summary\.md/,
    'validate.yml must run vf_qa_regression_pipeline.py --skip-raster'
  );
  assert.match(yml, /\$GITHUB_STEP_SUMMARY/, 'validate.yml must publish summaries to $GITHUB_STEP_SUMMARY');

  const newStepNames = [
    '2c. Foundry SCOPE Oversight & Domain Misfire Guard (Node)',
    '2d. Offline Font Binary & Unicode Security Scanner (Node)',
    '5b. Variable Font Multi-Axis & OpenType QA Pipeline (Python)',
  ];
  for (const stepName of newStepNames) {
    const idx = yml.indexOf(stepName);
    assert.ok(idx !== -1, `validate.yml must contain step "${stepName}"`);
    const nextStep = yml.indexOf('\n      - name:', idx + stepName.length);
    const block = yml.slice(idx, nextStep === -1 ? yml.length : nextStep);
    assert.ok(!block.includes('${{'), `Step "${stepName}" must not interpolate raw \${{ expressions`);
  }

  const prTpl = fs.readFileSync(path.join('.github', 'PULL_REQUEST_TEMPLATE.md'), 'utf8');
  assert.match(prTpl, /## Foundry SCOPE Oversight Record/, 'PR template must include SCOPE Oversight Record heading');
  assert.match(prTpl, /1\. \*\*SCOPE Tier & Loop Cap\*\*:/, 'PR template must include line 1 of Oversight Record');
  assert.match(prTpl, /4\. \*\*Seam to Challenge\*\*:/, 'PR template must include line 4 of Oversight Record');
  assert.match(prTpl, /## Visual Specimen Proof/, 'PR template must include Visual Specimen Proof section');
});
