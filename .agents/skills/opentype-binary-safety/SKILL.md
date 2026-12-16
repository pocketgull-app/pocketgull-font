---
name: opentype-binary-safety
description: Enforce Zero-VM OpenType binary memory safety, 2-byte word alignment, 1000 UPM metrics, fixed 600 UPM monospace pitch, and Fontspector v1.9.0 invariants.
---
# OpenType Binary Memory Safety & Metric Invariants

1. **Zero-VM Table Policy (CVE-2026-113679 / CVE-2026-113680 Defense)**:
   - Compiled fonts under `fonts/ttf/` and `fonts/woff2/` MUST NOT contain TrueType bytecode VM tables (`fpgm`, `prep`, `cvt `) or HarfBuzz `Wasm` shaper tables. Verified by `scripts/scan-font-security.mjs`.
2. **2-Byte Word Alignment (`loca` & `glyf`)**:
   - Every `glyf` record MUST be padded to an even byte length so every `loca[i]` offset satisfies `loca[i] % 2 == 0` (preventing DirectWrite and Chromium OTS eviction).
3. **Reserved Bit-7 Flag Clearing**:
   - Every TrueType `glyf` contour point flag MUST clear bit 7 (`flag & 0x3F`) after quadratic `Cu2Qu` conversion.
4. **Canonical Metrics**:
   - `1000 UPM` em-square across all families (`USE_TYPO_METRICS` bit 7 set; `sTypoAscender = 780`, `sTypoDescender = -180`, `sTypoLineGap = 100`).
   - `PocketGullMono-*` cuts enforce `isFixedPitch = 1`, `OS/2.panose.bProportion = 9`, and exact `600 UPM` advance width across every glyph.
