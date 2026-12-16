---
name: foundry-release-ssot
description: Maintain SemVer Single-Source-of-Truth parity across package.json, multi-channel registries, Observatory 125+ CSP hashes, CORP cross-origin font headers, and CodeQL Default Setup.
---
# Foundry Release SSOT, Cross-Origin Headers & CI Invariants

1. **SemVer Single Source of Truth (`package.json`)**:
   - Every version bump in `package.json` MUST synchronize `.zenodo.json`, `CITATION.cff`, `GEMINI.md`, `fonts/opentype-manifest.json`, `distribution/python/pocketgull_math/__init__.py`, `distribution/latex/pocketgull-math.sty`, `distribution/quarto/_extension.yml`, `distribution/r/DESCRIPTION`, `distribution/apple/swift/Sources/PocketGullFont/PocketGullFont.swift`, `distribution/homebrew/font-pocketgull.rb` (plus `pocketgull-app/homebrew-tap`), and `distribution/winget/PocketGull.Font/`.
2. **Mozilla HTTP Observatory `125/100` & Cross-Origin Font Delivery**:
   - Document root enforces `Cross-Origin-Resource-Policy: same-origin` and hash-pinned `script-src` CSP (zero `'unsafe-inline'` or `'unsafe-eval'`) in both `_headers` and `firebase.json`.
   - Embeddable font binaries (`/fonts/**`, `*.woff2`, `*.ttf`) and CDN stylesheets (`/fonts.css`, `/pocketgull.css`, `/css/npm/*`) MUST declare **both** `Access-Control-Allow-Origin: *` and `Cross-Origin-Resource-Policy: cross-origin` identically in `_headers` and `firebase.json` so `COEP: credentialless` properties (`pocketgull.app`, `pocketgull.com`, `journal.pocketgull.com`) load fonts without `NotSameOrigin` blocks.
3. **CodeQL Default Setup & Institutional Hygiene**:
   - **NEVER** create `.github/workflows/codeql.yml` (native Default Setup is active; workflow files cause SARIF conflicts).
   - Zero runtime dependencies in `package.json`; zero workstation paths or personal founder identifiers anywhere in tracked files.
