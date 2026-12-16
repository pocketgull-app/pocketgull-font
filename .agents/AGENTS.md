# PocketGull Typefoundry — Agent Governance & Progressive-Disclosure Skills

All AI coding agents operating inside `pocketgull-app/pocketgull-font` MUST obey `GEMINI.md` and consult the progressive-disclosure foundry skills under `.agents/skills/` before editing OpenType binaries, UFO/compiler pipelines, specimen HTML/JS, or distribution manifests:

1. **`.agents/skills/codebook/SKILL.md`** — Public Craft Codebook operating postures (`gemba`, `pilpul`, `shokunin`, `fortel`, `bricolage`, `via negativa`, `sprezzatura`, `ma`, `kintsugi`, `nemawashi`, `zanshin`, `scope`) and the 4-line Foundry Oversight Record (OSR).
2. **`.agents/skills/opentype-binary-safety/SKILL.md`** — Zero-VM OpenType binary invariants (no `fpgm`/`prep`/`cvt `/`Wasm` tables, `loca[i] % 2 == 0` 2-byte word alignment, reserved bit-7 flag clearing, 1000 UPM em-square, fixed 600 UPM `PocketGullMono`, and Fontspector v1.9.0 gates).
3. **`.agents/skills/ismp-sloan-undrip/SKILL.md`** — Louise Sloan 5:1 optotype legibility, ISMP medication disambiguation (`0`/`l`/`I`/`Z`), 256-cell ISO 11548 Braille, UNDRIP Articles 11/13/14/24/31 multi-script sovereignty, and Negative Space boundaries (non-SaMD, non-ASL-translator, zero DOM overlays, zero telemetry).
4. **`.agents/skills/foundry-release-ssot/SKILL.md`** — `package.json` SemVer SSOT parity across `.zenodo.json`, `CITATION.cff`, Homebrew, WinGet, Python, LaTeX, Apple SwiftPM, Firebase Hosting (`font.pocketgull.app`), `_headers` ↔ `firebase.json` `Cross-Origin-Resource-Policy` parity, and GitHub CodeQL Default Setup (never add `.github/workflows/codeql.yml`).

## Mandatory Pre-Commit Verification
- `npm run test:unit` (all `test/*.test.mjs` invariant suites must pass)
- `npm run register:guard` (zero private/backstage vocabulary leaks)
- `npm run scope:triage -- --staged` (Foundry SCOPE Risk x Alignment triage & 4-line Oversight Record)
- Institutional attribution (`The PocketGull Project Authors <leads@pocketgull.app>` or `<licensing@pocketgull.app>`) and DCO `Signed-off-by` on every commit.
