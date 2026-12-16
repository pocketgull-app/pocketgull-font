---
name: codebook
description: Foundry craft operating modes and SCOPE proportionate-escalation governance for PocketGull Typefoundry. Activate before multi-file edits, OpenType compiler changes, specimen updates, or PR handoffs.
---
# PocketGull Foundry Craft Codebook & SCOPE Protocol

## Core Foundry Postures
- **`gemba`**: Inspect binary SFNT tables, Fontspector output, and live test assertions directly before proposing fixes.
- **`pilpul`**: Hunt unaligned `loca` offsets, DOM XSS sinks, CSP hash mismatches, `Cross-Origin-Resource-Policy` blocks, and SemVer drift.
- **`shokunin`**: Enforce 2-byte word alignment (`loca[i] % 2 == 0`), bit-7 flag masking (`flag & 0x3F`), zero runtime npm dependencies, and deterministic builds.
- **`fortel` + `bricolage`**: Prefer concise Node 24 / Dart 3.11 / Python 3.11 stdlib verification over adding third-party packages.
- **`sprezzatura` + `ma`**: Keep specimen typography calm, legible, and Ramsian (*Weniger, aber besser*) with zero clutter below `16px`.
- **`nemawashi` + `zanshin`**: Synchronize downstream registries (Homebrew, WinGet, SwiftPM, Python, LaTeX, Zenodo) and re-run `npm run test:unit` + `npm run register:guard` post-change.

## Domain Misfire Prohibition
Informal or expressive literary postures (`wabi-sabi`, `duende`, `ostranenie`) are **strictly prohibited** on OpenType binary tables, ISMP clinical disambiguation glyphs, UNDRIP sovereign scripts, CSP/Observatory security headers, and SemVer SSOT manifests (`scripts/foundry_scope_guard.mjs` exits `2`). Enforce `pilpul + shokunin + gemba` instead.

## 4-Line Foundry Oversight Record (`scope`)
Run `npm run scope:triage` and attach the 4-line Oversight Record to every PR:
1. **SCOPE Tier & Loop Cap**: `Risk x Alignment` classification, changed LOC vs. comprehension cap (`HIGH <= 150`, `MEDIUM <= 350`, `LOW <= 600`), and active craft chord.
2. **Decisions & Surface**: Touched foundry surfaces, SFNT/manifest contracts, and header rules.
3. **Established Assurance**: Executed test and guard commands (`npm run test:unit`, `npm run register:guard`, `dart run tool/pocketgull_foundry.dart audit`).
4. **Seam to Challenge**: The exact typographic, binary, or cross-origin boundary where human review should push hardest.
