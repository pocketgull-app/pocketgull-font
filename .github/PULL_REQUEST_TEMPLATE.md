## Summary
<!-- Briefly describe what this PR changes and why. -->

## License & Boundary Check
- [ ] Font assets (`.ttf`, `.woff2`, `.ufo`, `.glyphs`) adhere to **SIL OFL 1.1** (`OFL.txt`, zero Reserved Font Names).
- [ ] Tooling, web studios, CSS, and scripts adhere to **Apache License 2.0** (`LICENSE-APACHE-2.0.txt`).
- [ ] Negative Space Invariants respected (passive optometric clarity only; zero telemetry, zero PHI egress, zero diagnostic/SaMD claims).

## Pre-Flight Verification
- [ ] `dart run tool/pocketgull_foundry.dart audit` (2-byte `loca` alignment, bit-7 cleared, W3C OTS valid)
- [ ] `npm run test:unit` (automated SWE, CSP, security & FACTS invariants)
- [ ] `npm run qa:vf` (if variable fonts, `fonts.css`, or SRI manifests changed)
- [ ] Commits include DCO sign-off (`git commit -s`)
