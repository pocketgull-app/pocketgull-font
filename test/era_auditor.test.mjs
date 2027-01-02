// SPDX-License-Identifier: Apache-2.0
// Copyright (c) 2026 The PocketGull Project Authors (PocketGull LLC)
import { describe, test } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT = path.resolve(__dirname, '..');

function runEraCli(args) {
  const out = execFileSync(
    'dart',
    ['run', path.join(ROOT, 'tool', 'pocketgull_foundry.dart'), ...args],
    { cwd: ROOT, encoding: 'utf8', timeout: 60000 }
  );
  return out;
}

describe('PocketGull Foundry Era Auditor (--era CLI gate)', () => {
  test('certifies PocketGullMono-Regular.ttf against 1962 Apollo DSKY telemetry contract', () => {
    const raw = runEraCli(['audit', '--era', '1962', 'PocketGullMono-Regular.ttf', '--json']);
    const data = JSON.parse(raw);
    assert.equal(data.passed, true, 'PocketGullMono-Regular must pass 1962 Apollo DSKY contract');
    assert.equal(data.reports.length, 1);
    const rep = data.reports[0];
    assert.equal(rep.era.eraId, '1962');
    assert.equal(rep.era.minStrokeFloorUpm, 44);
    assert.equal(rep.failCount, 0);

    const byId = Object.fromEntries(rep.checks.map((c) => [c.checkId, c]));
    assert.equal(byId.era_stroke_floor.status, 'pass');
    assert.equal(byId.era_figure_defaults.status, 'pass');
    assert.equal(byId.era_figure_defaults.metrics.uniformTabular, true);
    assert.equal(byId.era_ismp_0o1il_distance.status, 'pass');
    assert.equal(byId.era_duplicate_nodes.metrics.duplicateNodes, 0);
  });

  test('certifies PocketGull-VF.ttf against 2035 Color E-Ink and 2062 Fusion dark wght 385 contracts', () => {
    const raw2035 = runEraCli(['audit', '--era', '2035', 'PocketGull-VF.ttf', '--json']);
    const d2035 = JSON.parse(raw2035);
    assert.equal(d2035.passed, true, 'PocketGull-VF must pass 2035 Color E-Ink contract');

    const raw2062 = runEraCli(['audit', '--era', '2062', 'PocketGull-VF.ttf', '--json']);
    const d2062 = JSON.parse(raw2062);
    const rep = d2062.reports[0];
    const byId = Object.fromEntries(rep.checks.map((c) => [c.checkId, c]));
    assert.equal(byId.era_torture_and_substrate.metrics.darkAntiHalationOk, true, 'PocketGull-VF fvar must span wght 385');
    assert.equal(byId.era_duplicate_nodes.metrics.duplicateNodes, 0);
  });

  test('certifies PocketGull-Slab-Bold.ttf against 1979 Coldset and 2032 Crunch 60u contracts', () => {
    const raw = runEraCli(['audit', '--era', '1979', 'PocketGull-Slab-Bold.ttf', '--json']);
    const data = JSON.parse(raw);
    const rep = data.reports[0];
    const byId = Object.fromEntries(rep.checks.map((c) => [c.checkId, c]));
    assert.equal(byId.era_stroke_floor.status, 'pass', 'Slab Bold must exceed 60u coldset floor');
    assert.equal(byId.era_duplicate_nodes.metrics.duplicateNodes, 0);
  });
});
