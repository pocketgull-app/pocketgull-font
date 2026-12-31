## Summary
<!-- Briefly describe what this PR changes and why. -->

## Foundry SCOPE Oversight Record
<!-- Paste output from `npm run scope:triage -- --staged` or `npm run scope:triage -- --base origin/main`. -->
1. **SCOPE Tier & Loop Cap**:
2. **Decisions & Surface**:
3. **Established Assurance**:
4. **Seam to Challenge**:

## Visual Specimen Proof (When Fonts or CSS Change)
<!-- Attach or embed rendered specimen PNG (e.g. from `scripts/vf_qa_regression_pipeline.py --sheet`). -->

## License & Boundary Check
- [ ] Font assets (`.ttf`, `.woff2`, `.ufo`, `.glyphs`) adhere to **SIL OFL 1.1** (`OFL.txt`, zero Reserved Font Names).
- [ ] Tooling, web studios, CSS, and scripts adhere to **Apache License 2.0** (`LICENSE-APACHE-2.0.txt`).
- [ ] Negative Space Invariants respected (passive optometric clarity only; zero telemetry, zero PHI egress, zero diagnostic/SaMD claims).

## Pre-Flight Verification
- [ ] `dart run tool/pocketgull_foundry.dart audit` (2-byte `loca` alignment, bit-7 cleared, W3C OTS valid)
- [ ] `npm run test:unit` (automated SWE, CSP, security & FACTS invariants)
- [ ] `npm run register:guard` (zero private/backstage token leaks)
- [ ] `npm run scope:triage -- --staged` (SCOPE tiering & domain misfire guard)
- [ ] `node scripts/scan-font-security.mjs` (zero Trojan Source / Fake Space / VM tables)
- [ ] `npm run qa:vf` (if variable fonts, `fonts.css`, or SRI manifests changed)
- [ ] Commits include DCO sign-off (`git commit -s`)
