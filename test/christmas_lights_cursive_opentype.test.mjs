// SPDX-License-Identifier: Apache-2.0
// Copyright (c) 2026 PocketGull LLC

import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const TTF_PATH = path.join(ROOT, 'christmas-lights', 'fonts', 'ChristmasLights-Cursive.ttf');
const WOFF2_PATH = path.join(ROOT, 'christmas-lights', 'fonts', 'ChristmasLights-Cursive.woff2');
const ZIP_PATH = path.join(ROOT, 'christmas-lights', 'fonts', 'ChristmasLights-Font-Complete.zip');

function parseSfntTables(buf) {
  const numTables = buf.readUInt16BE(4);
  const tables = new Map();
  for (let i = 0; i < numTables; i++) {
    const off = 12 + i * 16;
    const tag = buf.toString('ascii', off, off + 4);
    const tableOffset = buf.readUInt32BE(off + 8);
    const tableLength = buf.readUInt32BE(off + 12);
    tables.set(tag, { offset: tableOffset, length: tableLength });
  }
  return tables;
}

test('ChristmasLights-Cursive OpenType Binary: SFNT 2-byte alignment, COLRv1, 4-Palette CPAL, GSUB calt/ss01, and WOFF2 parity', () => {
  assert.ok(fs.existsSync(TTF_PATH), 'ChristmasLights-Cursive.ttf must exist');
  assert.ok(fs.existsSync(WOFF2_PATH), 'ChristmasLights-Cursive.woff2 must exist');
  assert.ok(fs.existsSync(ZIP_PATH), 'ChristmasLights-Font-Complete.zip must exist');

  const ttf = fs.readFileSync(TTF_PATH);
  const woff2 = fs.readFileSync(WOFF2_PATH);
  assert.equal(ttf.length % 2, 0, 'TTF must be 2-byte word aligned');
  assert.equal(ttf.readUInt32BE(0), 0x00010000, 'TTF must carry TrueType 0x00010000 sfntVersion');
  assert.equal(woff2.toString('ascii', 0, 4), 'wOF2', 'WOFF2 must carry wOF2 magic signature');
  assert.ok(woff2.length < ttf.length * 0.35, 'WOFF2 Brotli payload must compress cleanly (<35% of TTF)');

  const tables = parseSfntTables(ttf);
  for (const req of ['head', 'hhea', 'maxp', 'OS/2', 'hmtx', 'cmap', 'glyf', 'name', 'post', 'COLR', 'CPAL', 'GSUB']) {
    assert.ok(tables.has(req), `Missing mandatory OpenType table ${req}`);
  }

  // Verify COLR version === 1
  const colr = tables.get('COLR');
  assert.equal(ttf.readUInt16BE(colr.offset), 1, 'COLR table must be COLRv1 (version 1)');

  // Verify CPAL has 4 palettes x 13 color records
  const cpal = tables.get('CPAL');
  const numPaletteEntries = ttf.readUInt16BE(cpal.offset + 2);
  const numPalettes = ttf.readUInt16BE(cpal.offset + 4);
  assert.equal(numPaletteEntries, 13, 'CPAL must expose 13 color slots per palette');
  assert.equal(numPalettes, 4, 'CPAL must expose 4 palettes (Hearth, Baryta Print, Gingerbread, Vintage Multi)');

  // Verify GSUB contains calt and ss01 feature tags
  const gsub = tables.get('GSUB');
  const gsubSlice = ttf.subarray(gsub.offset, gsub.offset + gsub.length).toString('latin1');
  assert.ok(gsubSlice.includes('calt'), 'GSUB must declare calt contextual high-bridge join feature');
  assert.ok(gsubSlice.includes('ss01'), 'GSUB must declare ss01 lowercase continuous-cord stylistic set');

  // Verify Version >= 4.100 & zero legacy metadata in name table
  const nameTbl = tables.get('name');
  const nameAscii = ttf.subarray(nameTbl.offset, nameTbl.offset + nameTbl.length).toString('latin1').replace(/\0/g, '');
  assert.ok(nameAscii.includes('Version 4.100'), 'nameID 5 must declare Version 4.100 (>= 3.100 gate)');
  assert.ok(!nameAscii.includes('Font Diner'), 'Must not contain banned third-party metadata');

  // Verify ZIP central directory embeds ChristmasLights-Cursive.{ttf,woff2}
  const zipLatin = fs.readFileSync(ZIP_PATH).toString('latin1');
  assert.ok(zipLatin.includes('ChristmasLights-Font/fonts/ChristmasLights-Cursive.ttf'));
  assert.ok(zipLatin.includes('ChristmasLights-Font/fonts/ChristmasLights-Cursive.woff2'));
});
