// SPDX-License-Identifier: Apache-2.0
/**
 * PocketGull Typefoundry SCOPE Proportionate Escalation & Domain Misfire Guard
 *
 * Implements Staged Change Oversight with Proportionate Escalation (SCOPE)
 * across Initial -> Agent -> Developer -> Independent review stages, ratcheting
 * Change Risk and Alignment Need across OpenType binary compilation, ISMP/Sloan/UNDRIP
 * typographic invariants, HTTP Observatory / CSP security headers, and multi-channel
 * SemVer SSOT distribution manifests, emitting a 4-line Foundry Oversight Record (OSR).
 */

import { execFileSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '..');

const LEVEL_RANK = { LOW: 1, MEDIUM: 2, HIGH: 3 };

export const LOOP_LINE_CAPS = {
  HIGH: 150,
  MEDIUM: 350,
  LOW: 600,
};

export const FOUNDRY_MISFIRE_MODES = new Set([
  'wabi-sabi',
  'wabi_sabi',
  'wabisabi',
  'duende',
  'ostranenie',
]);

const OPENTYPE_BINARY_PATTERNS = [
  { label: 'Compiled OpenType / WOFF2 binary or SFNT manifest', re: /^(?:fonts\/|ofl\/)/i },
  { label: 'UFO glyph / GPOS feature / compiler pipeline', re: /^(?:sources\/|tool\/|scripts\/(?:compile_|cure_|fix_|scan-font-security|run-font-validator))/i },
  { label: 'ISMP / Sloan / UNDRIP / Fontspector validation standard', re: /(?:fontspector|ismp|sloan|undrip|braille)/i },
];

const SECURITY_HEADER_CI_PATTERNS = [
  { label: 'HTTP Observatory / CSP / CORP edge headers', re: /^(?:_headers|firebase\.json|api\/)$/i },
  { label: 'CI/CD release, OIDC publish, or security workflow', re: /^(?:\.github\/workflows\/|Dockerfile)/i },
];

const SSOT_DISTRIBUTION_PATTERNS = [
  { label: 'SemVer SSOT & academic citation manifest', re: /^(?:package\.json|CITATION\.cff|\.zenodo\.json|METADATA\.pb|CHECKSUMS\.sha256)$/i },
  { label: 'Multi-channel registry package manifest', re: /^distribution\//i },
  { label: 'Foundry governance & progressive-disclosure skills', re: /^(?:GEMINI\.md|GOVERNANCE\.md|\.agents\/)/i },
];

const SPECIMEN_UX_PATTERNS = [
  { label: 'Interactive specimen studio or CSS stylesheet', re: /(?:\.html$|^css\/|^js\/|^fonts\.css$|^pocketgull\.css$)/i },
];

function maxLevel(a, b) {
  return LEVEL_RANK[a] >= LEVEL_RANK[b] ? a : b;
}

function normalizeLevel(raw, fallback = 'LOW') {
  if (!raw) return fallback;
  const up = String(raw).trim().toUpperCase();
  if (up === 'MED') return 'MEDIUM';
  return LEVEL_RANK[up] ? up : fallback;
}

export function classifyFoundryBucket(filePath) {
  if (filePath.startsWith('fonts/') || filePath.startsWith('sources/') || filePath.startsWith('tool/')) {
    return 'opentype-engine';
  }
  if (filePath.startsWith('distribution/')) return 'distribution-registries';
  if (filePath === '_headers' || filePath === 'firebase.json' || filePath.startsWith('.github/') || filePath.startsWith('.agents/')) {
    return 'governance-security-ci';
  }
  if (filePath.startsWith('scripts/') || filePath.startsWith('test/')) return 'qa-tooling';
  if (filePath.endsWith('.html') || filePath.endsWith('.css') || filePath.startsWith('js/')) return 'specimen-web';
  if (filePath.startsWith('documentation/') || filePath.endsWith('.md')) return 'docs';
  return 'root-manifest';
}

export function parseDiffStats(diffText) {
  const files = new Map();
  if (!diffText) return [];

  let currentFile = null;
  for (const line of diffText.split(/\r?\n/)) {
    if (line.startsWith('diff --git ')) {
      const m = line.match(/^diff --git a\/(.+?) b\/(.+)$/);
      if (m) {
        currentFile = m[2].trim();
        if (!files.has(currentFile)) {
          files.set(currentFile, { path: currentFile, added: 0, deleted: 0 });
        }
      }
      continue;
    }
    if (line.startsWith('+++ b/')) {
      currentFile = line.slice(6).trim();
      if (!files.has(currentFile)) {
        files.set(currentFile, { path: currentFile, added: 0, deleted: 0 });
      }
      continue;
    }
    if (!currentFile) continue;
    const entry = files.get(currentFile);
    if (line.startsWith('+') && !line.startsWith('+++')) {
      entry.added++;
    } else if (line.startsWith('-') && !line.startsWith('---')) {
      entry.deleted++;
    }
  }
  return Array.from(files.values());
}

export function parseRequestedModes(modeInput) {
  if (!modeInput) return [];
  return String(modeInput)
    .toLowerCase()
    .split(/[+,/|\s]+/)
    .map((t) => t.trim())
    .filter(Boolean);
}

export function evaluateFoundryScopeDiff(diffText, options = {}) {
  const fileStats = parseDiffStats(diffText);
  let risk = normalizeLevel(options.riskFloor, 'LOW');
  let alignment = normalizeLevel(options.alignmentFloor, 'LOW');

  const riskReasons = [];
  const alignmentReasons = [];
  const touchedSurfaces = new Set();
  const buckets = new Set();
  const highRigorFiles = [];

  let totalAdded = 0;
  let totalDeleted = 0;

  for (const f of fileStats) {
    const isLock = f.path.endsWith('package-lock.json') || f.path.endsWith('.lock');
    if (!isLock) {
      totalAdded += f.added;
      totalDeleted += f.deleted;
    }
    buckets.add(classifyFoundryBucket(f.path));

    for (const pat of OPENTYPE_BINARY_PATTERNS) {
      if (pat.re.test(f.path)) {
        risk = maxLevel(risk, 'HIGH');
        touchedSurfaces.add('opentype_binary');
        riskReasons.push(`${pat.label} (${f.path})`);
        highRigorFiles.push(f.path);
        break;
      }
    }
    for (const pat of SECURITY_HEADER_CI_PATTERNS) {
      if (pat.re.test(f.path)) {
        risk = maxLevel(risk, 'HIGH');
        touchedSurfaces.add('security_headers_ci');
        riskReasons.push(`${pat.label} (${f.path})`);
        highRigorFiles.push(f.path);
        break;
      }
    }
    for (const pat of SSOT_DISTRIBUTION_PATTERNS) {
      if (pat.re.test(f.path)) {
        alignment = maxLevel(alignment, 'HIGH');
        touchedSurfaces.add('ssot_distribution');
        alignmentReasons.push(`${pat.label} (${f.path})`);
        highRigorFiles.push(f.path);
        break;
      }
    }
    for (const pat of SPECIMEN_UX_PATTERNS) {
      if (pat.re.test(f.path)) {
        touchedSurfaces.add('specimen_ux');
        risk = maxLevel(risk, 'MEDIUM');
        break;
      }
    }
    if (f.path.startsWith('scripts/') || f.path.startsWith('test/')) {
      risk = maxLevel(risk, 'MEDIUM');
    }
  }

  const totalChangedLines = totalAdded + totalDeleted;
  if (totalChangedLines > 350) {
    risk = maxLevel(risk, 'MEDIUM');
  }

  const nonDocBuckets = Array.from(buckets).filter((b) => b !== 'docs');
  if (nonDocBuckets.length >= 3) {
    alignment = maxLevel(alignment, 'HIGH');
    alignmentReasons.push(`Cross-foundry change spanning ${nonDocBuckets.length} surfaces (${nonDocBuckets.join(', ')})`);
  } else if (nonDocBuckets.length === 2) {
    alignment = maxLevel(alignment, 'MEDIUM');
    alignmentReasons.push(`Dual-surface change (${nonDocBuckets.join(', ')})`);
  }

  const loopCap = LOOP_LINE_CAPS[risk];
  const exceedsLoopCap = totalChangedLines > loopCap;

  const requestedModes = parseRequestedModes(options.mode);
  const misfires = [];
  const hasHighRigorSurface =
    touchedSurfaces.has('opentype_binary') ||
    touchedSurfaces.has('security_headers_ci') ||
    touchedSurfaces.has('ssot_distribution');

  if (hasHighRigorSurface && requestedModes.length > 0) {
    for (const m of requestedModes) {
      if (FOUNDRY_MISFIRE_MODES.has(m)) {
        misfires.push(
          `Mode "${m}" is prohibited on OpenType binary / ISMP / UNDRIP / Security Header / SSOT surfaces (${highRigorFiles.slice(0, 3).join(', ')}). Enforce "pilpul + shokunin + gemba" instead.`
        );
      }
    }
  }

  const chord = [];
  if (touchedSurfaces.has('opentype_binary') || touchedSurfaces.has('security_headers_ci')) {
    chord.push('pilpul', 'shokunin', 'gemba');
  }
  if (alignment === 'HIGH') {
    chord.push('nemawashi');
  }
  if (touchedSurfaces.has('specimen_ux')) {
    chord.push('sprezzatura', 'ma');
  }
  if (chord.length === 0) {
    chord.push('fortel', 'zanshin');
  }

  const stages = ['Initial', 'Agent', 'Developer'];
  if (risk === 'HIGH' || alignment === 'HIGH') {
    stages.push('Independent');
  }

  const surfaceList = Array.from(touchedSurfaces).join(', ') || 'docs_or_local';
  const topFiles = fileStats.slice(0, 4).map((f) => f.path).join(', ') || 'clean tree';
  const seam = touchedSurfaces.has('opentype_binary')
    ? 'Verify 2-byte loca word alignment (loca[i] % 2 == 0), zero VM tables, and Fontspector v1.9.0 zero-WARN gate.'
    : touchedSurfaces.has('security_headers_ci')
      ? 'Verify _headers <-> firebase.json CSP SHA-256 script hashes and Cross-Origin-Resource-Policy: cross-origin font/CSS parity.'
      : alignment === 'HIGH'
        ? 'Verify package.json SemVer SSOT sync across .zenodo.json, Homebrew, WinGet, Python, LaTeX, and SwiftPM.'
        : 'Confirm specimen DOM safety (zero innerHTML interpolation) and WCAG 2.2 AAA legibility.';

  const oversightRecord = [
    `1. SCOPE Tier & Loop Cap: Risk=${risk} x Alignment=${alignment} | ${totalChangedLines}/${loopCap} LOC (${exceedsLoopCap ? 'SPLIT RECOMMENDED' : 'within cap'}) | Stages: ${stages.join(' -> ')} | Chord: ${chord.join(' + ')}`,
    `2. Decisions & Surface: ${fileStats.length} file(s) across [${surfaceList}] (${topFiles})`,
    `3. Established Assurance: npm run test:unit + npm run register:guard${touchedSurfaces.has('opentype_binary') ? ' + dart run tool/pocketgull_foundry.dart audit' : ''}`,
    `4. Seam to Challenge: ${seam}`,
  ];

  return {
    risk,
    alignment,
    totalAdded,
    totalDeleted,
    totalChangedLines,
    loopCap,
    exceedsLoopCap,
    stages,
    recommendedChord: chord,
    touchedSurfaces: Array.from(touchedSurfaces),
    riskReasons,
    alignmentReasons,
    misfires,
    oversightRecord,
  };
}

function runGit(args) {
  try {
    return execFileSync('git', args, {
      cwd: ROOT_DIR,
      encoding: 'utf8',
      maxBuffer: 32 * 1024 * 1024,
      stdio: ['ignore', 'pipe', 'ignore'],
    });
  } catch {
    return '';
  }
}

function main() {
  const args = process.argv.slice(2);
  const modeIdx = args.indexOf('--mode');
  const mode = modeIdx !== -1 ? args[modeIdx + 1] : '';
  const strictLoop = args.includes('--strict-loop');

  let diffText = '';
  if (args.includes('--staged')) {
    diffText = runGit(['diff', '--cached', '--no-color']);
  } else {
    const baseIdx = args.indexOf('--base');
    if (baseIdx !== -1 && args[baseIdx + 1]) {
      diffText = runGit(['diff', `${args[baseIdx + 1]}...HEAD`, '--no-color']);
    } else {
      diffText = runGit(['diff', 'HEAD', '--no-color']) || runGit(['show', '--format=', 'HEAD', '--no-color']);
    }
  }

  const report = evaluateFoundryScopeDiff(diffText, { mode });

  if (args.includes('--json')) {
    console.log(JSON.stringify(report, null, 2));
  } else {
    console.log('\n=== PocketGull Foundry SCOPE Oversight Record ===');
    for (const line of report.oversightRecord) {
      console.log(line);
    }
    console.log('');
  }

  if (report.misfires.length > 0) {
    for (const err of report.misfires) {
      console.error(`❌ [SCOPE MISFIRE] ${err}`);
    }
    process.exit(2);
  }

  if (strictLoop && report.exceedsLoopCap) {
    console.error(
      `❌ [SCOPE LOOP CAP] Diff size (${report.totalChangedLines} LOC) exceeds ${report.risk} comprehension cap (${report.loopCap} LOC). Split into atomic commits.`
    );
    process.exit(3);
  }
}

const isDirectRun = process.argv[1] && path.resolve(process.argv[1]) === __filename;
if (isDirectRun) {
  main();
}
