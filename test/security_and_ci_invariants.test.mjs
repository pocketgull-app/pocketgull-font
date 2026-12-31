import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

test('CI Invariant: .github/workflows/codeql.yml must NOT exist (Default Setup active)', () => {
  const codeqlWorkflowPath = path.join('.github', 'workflows', 'codeql.yml');
  const exists = fs.existsSync(codeqlWorkflowPath);
  assert.ok(
    !exists,
    'Conflicting workflow .github/workflows/codeql.yml detected! PocketGull uses GitHub native Default Setup for CodeQL SAST. Adding a manual codeql.yml causes SARIF upload rejection.'
  );
});

test('Security Invariant: asl_turntable_engine.js enforces strict alphanumeric validation on setChar', () => {
  const enginePath = path.join('js', 'asl_turntable_engine.js');
  assert.ok(fs.existsSync(enginePath), 'asl_turntable_engine.js must exist');
  const code = fs.readFileSync(enginePath, 'utf8');

  // Verify alphanumeric sanitation regex exists in setChar
  assert.match(
    code,
    /replace\(\/\[\^A-Z0-9\]\/g,\s*''\)/,
    'asl_turntable_engine.js must sanitize setChar input to [A-Z0-9] to prevent DOM XSS'
  );

  // Verify fallback SVG uses createElementNS and textContent rather than innerHTML interpolation
  assert.match(
    code,
    /document\.createElementNS\('http:\/\/www\.w3\.org\/2000\/svg',\s*'text'\)/,
    'asl_turntable_engine.js must use programmatic SVG text element with textContent'
  );
});

test('Security Invariant: asl_studio.html and sign_studio.html use safe DOM text nodes for cards and comparative views', () => {
  const files = ['asl_studio.html', 'sign_studio.html'];
  for (const f of files) {
    assert.ok(fs.existsSync(f), `${f} must exist`);
    const code = fs.readFileSync(f, 'utf8');

    // Ensure hand-char-label and posture-desc are populated via textContent
    assert.match(
      code,
      /charLabel\.textContent\s*=\s*char;/,
      `${f} must assign char to charLabel via textContent`
    );
    assert.match(
      code,
      /postureDesc\.textContent\s*=\s*data\.desc;/,
      `${f} must assign desc to postureDesc via textContent`
    );

    // Ensure comparative view builds DOM elements rather than innerHTML concatenation
    assert.match(
      code,
      /compBSL\.textContent\s*=\s*'';/,
      `${f} must clear compBSL using textContent`
    );
    assert.match(
      code,
      /compJSL\.textContent\s*=\s*'';/,
      `${f} must clear compJSL using textContent`
    );
  }
});

test('Governance Invariant: GOVERNANCE.md, GEMINI.md, and case studies enforce UNDRIP Typographic Accord', () => {
  const govPath = 'GOVERNANCE.md';
  assert.ok(fs.existsSync(govPath), 'GOVERNANCE.md must exist');
  const govText = fs.readFileSync(govPath, 'utf8');

  // Verify UNDRIP and specific key articles are mandated
  assert.match(govText, /United Nations Declaration on the Rights of Indigenous Peoples \(UNDRIP\)/);
  assert.match(govText, /Articles 13\.1 & 14\.1/);
  assert.match(govText, /Articles 11\.1 & 31\.1/);
  assert.match(govText, /Articles 13\.2 & 24\.1/);
  assert.match(govText, /OCAP® Principles/);
  assert.match(govText, /Free, Prior, and Informed Consent/);

  // Verify GEMINI.md and AGENTS.md document the sovereign charter
  const geminiText = fs.readFileSync('GEMINI.md', 'utf8');
  assert.match(geminiText, /Let Indigenous Scripts be Sovereign \(UNDRIP Accord\)/);

  // Verify Pan-Tribal case study cites UNDRIP
  const caseStudy07Path = path.join('documentation', 'case_studies', 'CASE_STUDY_07_PAN_TRIBAL_ORTHOGRAPHIES.md');
  const case07Text = fs.readFileSync(caseStudy07Path, 'utf8');
  assert.match(case07Text, /UNDRIP \(Articles 11, 13, 14, 24, 31\)/);
});

test('Typographic Invariant: Salishan GPOS mark/mkmk anchors and UFO sources present', () => {
  const ufoList = [
    'sources/PocketGull-Fineliner.ufo',
    'sources/PocketGull-Bold.ufo',
    'sources/PocketGull-Chiseltip.ufo',
    'sources/PocketGullMono-Regular.ufo'
  ];

  for (const ufo of ufoList) {
    // Check features.fea exists and defines mark and mkmk
    const feaPath = path.join(ufo, 'features.fea');
    assert.ok(fs.existsSync(feaPath), `${feaPath} must exist`);
    const feaContent = fs.readFileSync(feaPath, 'utf8');
    assert.match(feaContent, /feature mark/);
    assert.match(feaContent, /feature mkmk/);
    assert.match(feaContent, /MarkToBase_Salishan/);

    // Check base glyph glifs have calibrated anchors
    const xGlif = fs.readFileSync(path.join(ufo, 'glyphs', 'x.glif'), 'utf8');
    assert.match(xGlif, /<anchor\s+[^>]*name="top"/);

    const qGlif = fs.readFileSync(path.join(ufo, 'glyphs', 'q.glif'), 'utf8');
    assert.match(qGlif, /<anchor\s+[^>]*name="commaaccent"/);

    const kGlif = fs.readFileSync(path.join(ufo, 'glyphs', 'k.glif'), 'utf8');
    assert.match(kGlif, /<anchor\s+[^>]*name="commaaccent"/);
  }

  // Check forensic audit report exists
  const reportPath = path.join('documentation', 'reports', 'salishan_combining_marks_and_osage_audit.md');
  assert.ok(fs.existsSync(reportPath), 'Salishan & Osage audit report must exist');
});

test('Security Invariant: OWASP Anti-Automation (Honeypot, Rate Limiting, Input Limits) enforced on studio forms', () => {
  const formPages = ['asl_studio.html', 'sign_studio.html'];
  for (const page of formPages) {
    assert.ok(fs.existsSync(page), `${page} must exist`);
    const content = fs.readFileSync(page, 'utf8');

    // 1. Anti-bot honeypot field
    assert.match(content, /id="formHpWebsite"/, `${page} must contain honeypot input field`);
    assert.match(content, /tabindex="-1"/, `${page} honeypot must be excluded from keyboard tab order`);

    // 2. Input length bounds (OWASP ASVS V5)
    assert.match(content, /id="formTargetLetter"[^>]*maxlength="64"/, `${page} must cap formTargetLetter length`);
    assert.match(content, /id="formComments"[^>]*maxlength="2000"/, `${page} must cap formComments length`);

    // 3. Script validation, sanitization, time-trap, and cooldown
    assert.match(content, /function validateSubmission\(\)/, `${page} must define validateSubmission guard`);
    assert.match(content, /function sanitizeInput\(/, `${page} must sanitize user inputs`);
    assert.match(content, /SUBMIT_COOLDOWN_MS/, `${page} must declare submission cooldown rate limiter`);
    assert.match(content, /MIN_INTERACTION_MS/, `${page} must declare time-trap anti-bot delay`);
  }

  // Verify index.html Doc Drill input limits and rate limiting
  const indexContent = fs.readFileSync('index.html', 'utf8');
  assert.match(indexContent, /id="drillInput"[^>]*maxlength="300"/, 'index.html drillInput must cap length at 300 chars');
  assert.match(indexContent, /DRILL_SUBMIT_COOLDOWN_MS/, 'index.html must throttle Doc Drill submissions');
});

test('Security & CodeQL SAST: Web MIDI & Laboratory controllers enforce strict bounds and sanitization', () => {
  const indexContent = fs.readFileSync('index.html', 'utf8');

  // 1. Web MIDI strict byte masking and clamping
  assert.match(indexContent, /status\s*=\s*Number\(msg\.data\[0\]\)\s*&\s*0xFF/, 'Web MIDI must mask status byte to 8 bits');
  assert.match(indexContent, /noteNumber\s*=\s*Number\(msg\.data\[1\]\)\s*&\s*0x7F/, 'Web MIDI must mask note number to 7 bits');
  assert.match(indexContent, /rawVel\s*=\s*Number\(msg\.data\[2\]\)\s*&\s*0x7F/, 'Web MIDI must mask velocity byte to 7 bits');
  assert.match(indexContent, /Math\.min\(127,\s*Math\.max\(1,\s*rawVel\)\)/, 'Web MIDI must clamp velocity within [1, 127]');

  // 2. Safe DOM manipulation in Audio Simulator
  assert.match(indexContent, /window\.toggleAudioTelemetrySim\s*=/, 'index.html must export toggleAudioTelemetrySim');
  assert.match(indexContent, /window\.setDaltonismFilter\s*=/, 'index.html must export setDaltonismFilter');
  assert.match(indexContent, /window\.switchSciTab\s*=/, 'index.html must export switchSciTab');
});

test('Global Health Atlas & World Map Studio Invariants: Authentic Cree Syllabics, Negative Space Compliance, and CSS/JSON Exporter', () => {
  const indexContent = fs.readFileSync('index.html', 'utf8');

  // 1. Zero Katakana corruption in Cree Syllabics (must use ᐏန် U+140F U+1423, never Katakana ウィン)
  assert.ok(!indexContent.includes('ウィン'), 'Cree Syllabics must not contain corrupted Japanese Katakana ウィン');
  assert.ok(indexContent.includes('ᒥᔪ ᐱᒫᑎᓯᐏန်'), 'Cree Nation entry must contain authentic Cree Syllabics ᒥᔪ ᐱᒫᑎᓯᐏန်');
  assert.ok(indexContent.includes('ᓀᐦᐃᔭᐍᐏန်'), 'Doc Drill UNDRIP entry must contain authentic Cree Syllabics ᓀᐦᐃᔭᐍᐏန်');

  // 2. Negative Space Invariant #9.5: Zero mock milligram DOSE prescriptions in GLOBAL_HEALTH_ATLAS
  const atlasStart = indexContent.indexOf('const GLOBAL_HEALTH_ATLAS = [');
  const atlasEnd = indexContent.indexOf('function initWorldMapStudio()');
  assert.ok(atlasStart !== -1 && atlasEnd > atlasStart, 'GLOBAL_HEALTH_ATLAS block must exist');
  const atlasSection = indexContent.slice(atlasStart, atlasEnd);
  assert.ok(!/dosageAlert:\s*'DOSE:/i.test(atlasSection), 'GLOBAL_HEALTH_ATLAS must not contain mock milligram DOSE prescriptions');

  // 3. Dual CSS/JSON profile exporter and continent landmass click handlers
  assert.match(indexContent, /id="btnFormatCss"/, 'World Map HUD must include CSS format toggle button');
  assert.match(indexContent, /id="btnFormatJson"/, 'World Map HUD must include JSON format toggle button');
  assert.match(indexContent, /function buildCountryJson\(/, 'World Map studio must define deterministic JSON profile builder');
  assert.match(indexContent, /indigenous:\s*\{\s*x:\s*60,\s*y:\s*30,\s*w:\s*500,\s*h:\s*430\s*\}/, 'Indigenous region bounds must encompass South American and African sovereign scripts');

  // 4. Zero vertical scroll-hijacking & Sovereign 100% Offline 3-Mode World Map Architecture
  assert.ok(!indexContent.includes('pill.scrollIntoView'), 'selectCountry must not call pill.scrollIntoView (causes vertical viewport jump to Section 6/7)');
  assert.match(indexContent, /pillBar\.scrollTo\(/, 'selectCountry must scroll pillBar horizontally via pillBar.scrollTo');
  assert.ok(!indexContent.includes('id="viewSwitchGoogleMap"'), 'World Map Studio must retire CSP-blocked Google Maps Live toggle');
  assert.ok(!indexContent.includes('maps.googleapis.com/maps/api/js'), 'World Map Studio must operate 100% offline with zero third-party map script egress');
  assert.match(indexContent, /id="viewSwitchMap"/, 'World Map Studio must include Vector Map view toggle');
  assert.match(indexContent, /id="viewSwitchPavilion"/, 'World Map Studio must include By Country / Place view toggle');
  assert.match(indexContent, /id="atlasSearchInput"/, 'World Map Studio must include instant offline script/place filter input');
  assert.match(indexContent, /version:\s*'4\.0\.1'/, 'buildCountryJson must export v4.0.1 metadata');

  // 4b. Zero cleartext Google Maps API key sinks in index.html
  assert.ok(!indexContent.includes('GMAPS_STORAGE_KEY'), 'index.html must not define persistent GMAPS_STORAGE_KEY');
  assert.ok(!indexContent.includes('gmapsApiKeyInput'), 'index.html must not use password/apiKey sink naming that triggers CWE-312');

  // 5. Modular Written-Language Builder & Flag-Free Written Language Switcher
  assert.match(indexContent, /id="languagePackBuilder"/, 'Chapter 7 must include the interactive Mix Your Written Languages Builder');
  assert.match(indexContent, /function initLanguagePackBuilder\(\)/, 'index.html must define initLanguagePackBuilder()');
  assert.match(indexContent, /id="viewSwitchWrittenLang"/, 'World Map Studio must include the By Written Language switcher button');
  assert.match(indexContent, /WRITTEN_LANGUAGE_METADATA/, 'World Map Studio must define flag-free WRITTEN_LANGUAGE_METADATA mappings');
});

test('Kinetic Synesthetic Laboratory Invariant: Multi-Script Font Stacks, Intl.Segmenter, and BiDi Support', () => {
  const kineticPath = 'kinetic_laboratory.html';
  const kineticJsPath = path.join('js', 'kinetic_lab.js');
  assert.ok(fs.existsSync(kineticPath), 'kinetic_laboratory.html must exist');
  assert.ok(fs.existsSync(kineticJsPath), 'js/kinetic_lab.js must exist');
  const htmlCode = fs.readFileSync(kineticPath, 'utf8');
  const jsCode = fs.readFileSync(kineticJsPath, 'utf8');

  // 1. Font Stack declarations must include PocketGull Arabic and system fallbacks
  assert.match(htmlCode, /--sans-stack:[^;]*'PocketGull Arabic'/, 'kinetic_laboratory.html must include PocketGull Arabic in --sans-stack');
  assert.match(htmlCode, /--display-stack:[^;]*'PocketGull Arabic'/, 'kinetic_laboratory.html must include PocketGull Arabic in --display-stack');
  assert.match(htmlCode, /--mono-stack:[^;]*'PocketGull Arabic'/, 'kinetic_laboratory.html must include PocketGull Arabic in --mono-stack');
  assert.match(htmlCode, /<script\s+src="js\/kinetic_lab\.js"\s+defer><\/script>/, 'kinetic_laboratory.html must load js/kinetic_lab.js');
  assert.match(jsCode, /c\.font\s*=\s*[^]*PocketGull Arabic/, 'InstrumentGlyph.draw in js/kinetic_lab.js must declare PocketGull Arabic in canvas font');

  // 2. Grapheme cluster segmentation to preserve tashkil / diacritics
  assert.match(jsCode, /Intl\.Segmenter/, 'buildLayout in js/kinetic_lab.js must utilize Intl.Segmenter for grapheme cluster preservation');

  // 3. BiDi and RTL reading direction support
  assert.match(jsCode, /\\u0591-\\u07FF/, 'js/kinetic_lab.js must include RTL Unicode block detection');
  assert.match(htmlCode, /data-scale="maqam"/, 'kinetic_laboratory.html must provide Maqam scale preset');
  assert.match(htmlCode, /data-timpreset="arabic"/, 'kinetic_laboratory.html must provide Arabic contraption preset');

  // 4. CodeQL Alert #82 Invariant (js/incomplete-multi-character-sanitization):
  // Never strip <script tags via single-pass .replace(/<script...) in test suites; use indexOf/lastIndexOf boundaries.
  const testDirFiles = fs.readdirSync('test').filter((f) => f.endsWith('.mjs') || f.endsWith('.js'));
  for (const tf of testDirFiles) {
    if (tf === 'security_and_ci_invariants.test.mjs') continue;
    const tfContent = fs.readFileSync(path.join('test', tf), 'utf8');
    assert.ok(
      !tfContent.includes('.replace(/<script'),
      `test/${tf} must not use single-pass .replace(/<script...) (triggers CodeQL js/incomplete-multi-character-sanitization)`
    );
  }
});

test('Font Binary Security Scanner Invariant: rejects TrueType bytecode & HarfBuzz Wasm shaper VM tables (CVE-2026-113679 / CVE-2026-113680)', async () => {
  const { inspectSfntBuffer } = await import('../scripts/scan-font-security.mjs');

  // 1. Verify production PocketGull binary passes zero-VM & 2-byte loca alignment checks
  const prodBuf = fs.readFileSync(path.join('fonts', 'ttf', 'PocketGullMono-Regular.ttf'));
  const prodRes = inspectSfntBuffer(prodBuf, 'PocketGullMono-Regular.ttf');
  assert.equal(prodRes.valid, true, 'Production TTF must pass SFNT security inspection');
  assert.equal(prodRes.hasActiveBytecodeVm, false, 'Production TTF must contain zero active VM bytecode');
  assert.equal(prodRes.hasWasmShaper, false, 'Production TTF must not embed a HarfBuzz Wasm shaper table');
  assert.equal(prodRes.oddLocaOffsets, 0, 'Production TTF must have zero odd loca offsets');

  // 2. Verify synthetic SFNT buffer with embedded 'Wasm' table is immediately flagged and rejected
  const fakeWasmFont = Buffer.alloc(32, 0);
  fakeWasmFont.writeUInt32BE(0x00010000, 0); // TrueType sfntVersion
  fakeWasmFont.writeUInt16BE(1, 4);          // numTables = 1
  fakeWasmFont.write('Wasm', 12, 'ascii');   // HarfBuzz WebAssembly shaper tag (0x5761736D)
  fakeWasmFont.writeUInt32BE(28, 20);        // 4-byte aligned offset
  fakeWasmFont.writeUInt32BE(4, 24);         // 4-byte payload length
  const wasmRes = inspectSfntBuffer(fakeWasmFont, 'malicious-wasm.ttf');
  assert.equal(wasmRes.hasWasmShaper, true, 'Scanner must detect embedded Wasm shaper table');
  assert.equal(wasmRes.hasActiveBytecodeVm, true, 'Scanner must classify Wasm table as active in-font VM');
  assert.equal(wasmRes.valid, false, 'Scanner must mark fonts containing Wasm shaper tables invalid');
});

test('CI Invariant: deploy-pages.yml splits build/deploy jobs and waits for artifact metadata readiness', () => {
  const workflowPath = path.join('.github', 'workflows', 'deploy-pages.yml');
  assert.ok(fs.existsSync(workflowPath), 'deploy-pages.yml must exist');
  const yml = fs.readFileSync(workflowPath, 'utf8');

  assert.match(yml, /^concurrency:\s*\r?\n\s+group:\s*"pages"\s*\r?\n\s+cancel-in-progress:\s*false/m, 'concurrency must set cancel-in-progress: false');

  const buildIdx = yml.search(/^\s{2}build:\s*$/m);
  const deployIdx = yml.search(/^\s{2}deploy:\s*$/m);
  assert.ok(buildIdx !== -1 && deployIdx > buildIdx, 'jobs must define separate build and deploy jobs in order');

  const buildSection = yml.slice(buildIdx, deployIdx);
  const deploySection = yml.slice(deployIdx);

  assert.match(buildSection, /persist-credentials:\s*false/, 'actions/checkout in build must set persist-credentials: false');
  assert.match(
    buildSection,
    /for dir in fonts css js assets web documentation standards data christmas-lights audio; do/,
    'build job must stage christmas-lights and audio while excluding unused duplicate public/ and article/ directories from _site'
  );
  assert.ok(!/pages:\s*write/.test(buildSection), 'build job must not request pages: write');
  assert.ok(!/id-token:\s*write/.test(buildSection), 'build job must not request id-token: write');

  assert.match(deploySection, /^\s{4}needs:\s*build\s*$/m, 'deploy job must declare needs: build');
  assert.match(deploySection, /pages:\s*write/, 'deploy job must declare pages: write');
  assert.match(deploySection, /id-token:\s*write/, 'deploy job must declare id-token: write');

  const waitStepIdx = deploySection.indexOf('Wait for github-pages Artifact Metadata');
  const deployStepIdx = deploySection.indexOf('actions/deploy-pages');
  assert.ok(waitStepIdx !== -1 && deployStepIdx > waitStepIdx, 'Wait for github-pages Artifact Metadata step must precede actions/deploy-pages');

  const waitStep = deploySection.slice(waitStepIdx, deployStepIdx);
  assert.match(waitStep, /actions\/runs\/\$\{RUN_ID\}\/artifacts\?name=github-pages/, 'artifact readiness check must poll actions/runs/${RUN_ID}/artifacts?name=github-pages');
  const runBlockIdx = waitStep.indexOf('run:');
  assert.ok(runBlockIdx !== -1, 'Wait step must contain a run block');
  assert.ok(!waitStep.slice(runBlockIdx).includes('${{'), 'run block must not interpolate raw ${{ expressions (use env: variables)');
});

test('OpSec & Release Manifest Parity Invariant: zero hardcoded local user paths and v4.0.1 SSOT sync', () => {
  const pkg = JSON.parse(fs.readFileSync('package.json', 'utf8'));
  const zenodo = JSON.parse(fs.readFileSync('.zenodo.json', 'utf8'));
  assert.equal(zenodo.version, pkg.version, '.zenodo.json version must match package.json SSOT');
  assert.ok(Array.isArray(zenodo.creators) && zenodo.creators.length > 0, '.zenodo.json creators must be non-empty');
  for (const creator of zenodo.creators) {
    if (creator.orcid !== undefined) {
      const clean = String(creator.orcid).trim().replace(/^https?:\/\/orcid\.org\//, '');
      assert.match(clean, /^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$/, '.zenodo.json creator ORCID must match ISO 7064 syntax');
      const digits = clean.replace(/-/g, '');
      let total = 0;
      for (let i = 0; i < 15; i += 1) total = (total + Number(digits[i])) * 2;
      const expected = ((12 - (total % 11)) % 11) === 10 ? 'X' : String((12 - (total % 11)) % 11);
      assert.equal(digits[15], expected, '.zenodo.json creator ORCID must pass ISO 7064 Mod 11-2 check digit');
    }
  }
  const cff = fs.readFileSync('CITATION.cff', 'utf8');
  assert.match(cff, /^doi:\s*"10\.5281\/zenodo\.\d+"/m, 'CITATION.cff must declare a CERN Zenodo DOI');

  const pyInit = fs.readFileSync(path.join('distribution', 'python', 'pocketgull_math', '__init__.py'), 'utf8');
  const escapedPkgVer = pkg.version.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  assert.match(pyInit, new RegExp(`__version__\\s*=\\s*"${escapedPkgVer}"`), 'Python package __version__ must match package.json SSOT');

  const sty = fs.readFileSync(path.join('distribution', 'latex', 'pocketgull-math.sty'), 'utf8');
  assert.ok(sty.includes(`v${pkg.version}`), 'LaTeX pocketgull-math.sty must match package.json SSOT');

  // Commercial Foundry IP Guard: Sell finished fonts only — never expose commercial font-builder scripts in public tree
  const bannedPublicBuilders = [
    path.join('tool', 'compile_gearhead.dart'),
    path.join('tool', 'generate_gearhead_specimens.dart'),
    path.join('tool', 'foundry', 'groovy_sdf_engine.dart'),
    path.join('tool', 'foundry', 'gearhead_ufo_builder.dart'),
    path.join('scripts', 'package_gearhead_groovy_2_pro.py'),
    path.join('scripts', 'build_astrolabe_vf.py'),
    path.join('scripts', 'build_kumiko_font.py'),
    path.join('scripts', 'build_kumiko_vf.py'),
    path.join('scripts', 'build_secession_font.py'),
    path.join('scripts', 'build_secession_vf.py'),
    path.join('scripts', 'build_upcycled_botanica_kintsugi.py')
  ];
  for (const relBuilder of bannedPublicBuilders) {
    assert.equal(
      fs.existsSync(relBuilder),
      false,
      `${relBuilder} must reside in gitignored private/commercial-foundry-builders/, never in the public repository`
    );
  }

  const pathLeakPattern = /(?:[cC]:[\\/]Users[\\/]philg|\/mnt\/c\/Users\/philg|\/Users\/philgear)/;
  for (const dir of ['scripts', 'tool', 'documentation', 'standards', 'api']) {
    if (!fs.existsSync(dir)) continue;
    const stack = [dir];
    while (stack.length > 0) {
      const cur = stack.pop();
      for (const entry of fs.readdirSync(cur, { withFileTypes: true })) {
        const full = path.join(cur, entry.name);
        if (entry.isDirectory()) {
          if (entry.name === 'directml' || entry.name === '__pycache__' || entry.name === '.venv') continue;
          stack.push(full);
        } else if (/\.(py|mjs|js|dart|md|ps1)$/i.test(entry.name)) {
          const content = fs.readFileSync(full, 'utf8');
          assert.doesNotMatch(content, pathLeakPattern, `${full} must not contain hardcoded local workstation paths`);
        }
      }
    }
  }
});

test('Institutional Attribution Invariant: zero personal identity, GearArts, or personal ORCID/Registry leaks in public manifests and storefronts', () => {
  const identityLeakPattern = /\bphil(?:lip)?\s+gear\b|philgear@(?:gmail\.com)|phil@geararts|\bgeararts\b|philgear\.(?:dev|biz)|258869891|0009-0008-1372-5381/i;
  const criticalFiles = [
    'package.json',
    'CITATION.cff',
    '.zenodo.json',
    'METADATA.pb',
    'AUTHORS.txt',
    'CONTRIBUTORS.txt',
    'SECURITY.md',
    'GOVERNANCE.md',
    'TRADEMARKS.md',
    'FONTLOG.txt',
    'llms.txt',
    'index.html',
    'artisan_foundry.html',
    'christmas-lights/index.html',
    'commercial.html',
    'commercial-success.html',
    'philocardia_tactile_lab.html',
    'fonts.css',
    'fonts/foundry/COMMERCIAL_FOUNDRY_LICENSE.txt'
  ];
  for (const rel of criticalFiles) {
    assert.equal(fs.existsSync(rel), true, `${rel} must exist`);
    const content = fs.readFileSync(rel, 'utf8');
    assert.doesNotMatch(
      content,
      identityLeakPattern,
      `${rel} must use institutional PocketGull Project Authors / PocketGull LLC attribution`
    );
  }
  assert.equal(fs.existsSync('.mailmap'), false, '.mailmap must not exist in public repository');
  assert.equal(
    fs.existsSync(path.join('documentation', 'designer', 'philgear')),
    false,
    'documentation/designer/philgear must be replaced by institutional documentation/designer/pocketgull'
  );
  assert.equal(
    fs.existsSync(path.join('documentation', 'designer', 'pocketgull', 'info.pb')),
    true,
    'documentation/designer/pocketgull/info.pb must exist'
  );
});
