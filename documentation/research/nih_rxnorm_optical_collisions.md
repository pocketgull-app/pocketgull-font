# NIH RxNorm & FDA Look-Alike / Sound-Alike (LASA) Optical Collision Audit
**Source Script:** `scripts/audit_lasa_optical_metrics.py` (`documentation/research/lasa_optical_metrics.json`)  
**Measured Fonts:** `PocketGull-Regular.ttf` (v4.000, 8,319 codepoints, `cap/x=1.33`), `PocketGullMono-Regular.ttf` (v4.000, 6,617 codepoints, `cap/x=1.33`), and `Arial` (Windows baseline, 3,508 codepoints, `cap/x=1.38`)  
**Scope:** Exploratory typographic & raster-ink diagnostics only (not human-factors validation or SaMD efficacy evidence).

---

## 1. Purpose & Limitations
Look-alike / sound-alike (LASA) medication pairs pose known dispensing risks in clinical workflows. Distinctive glyph shapes (`0` with slash, curved `l`, serifed `I`, distinct `rn`/`m`) and ISMP Tall-Man casing can support legibility, **but typography alone does not prevent medication errors** and does not replace barcode scanning, independent verification, or controlled human-factors trials.

## 2. 10-Pair String, Shift-Isolated Segment & 3 px Blur Matrix (64 px)
**Metrics reported** (all generated from `scripts/audit_lasa_optical_metrics.py`):
- **Lev. Dist (lc)**: exact lowercase Levenshtein distance and similarity.
- **Case-Env. Delta**: `(|L_A - L_B| + positional upper/lower mismatches) / max(L_A, L_B) * 100%`.
- **Full Word (`1 - IoU`)**: baseline-aligned weighted Jaccard complement. Note that in proportional fonts, any advance-width difference (`dw`) shifts identical trailing suffixes horizontally and inflates divergence.
- **Seg-Only (TM)**: crops strictly to the differing middle syllable to remove identical-suffix shift bias.
- **Blur 3 px (lc -> TM)**: applies a 3 px Gaussian blur at 64 px to approximate lower visual acuity.

| Drug Pair (Tall-Man) | Lev. (lc) | Case-Env. | `PG-Reg` Full (lc -> TM) | `PG-Reg` Seg / Blur3 (TM) | `PG-Mono` Full (lc -> TM) | `Arial` Full (lc -> TM) | `Arial` Seg / Blur3 (TM) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `vinBLAStine` vs `vinCRIStine` | 3 (72.7%) | 0.0% | 64.5% -> 66.8% | 75.7% / 52.7% | 25.3% -> 32.2% | 58.5% -> 67.3% | 78.1% / 50.1% |
| `hydrOXYzine` vs `hydrALAZINE` | 3 (72.7%) | 36.4% | 53.8% -> 61.5% | 89.7% / 48.1% | 27.0% -> 53.2% | 48.0% -> 65.7% | 87.4% / 51.3% |
| `predniSONE` vs `prednisoLONE` | 2 (83.3%) | 33.3% | 30.2% -> 54.3% | 84.4% / 44.7% | 30.8% -> 46.4% | 30.7% -> 59.8% | 86.8% / 49.3% |
| `ceFAZolin` vs `cefTRIAXone` | 7 (36.4%) | 54.5% | 57.4% -> 73.8% | 83.3% / 61.6% | 60.9% -> 73.0% | 60.6% -> 70.7% | 81.7% / 59.0% |
| `EPINEPHrine` vs `ePHEDrine` | 4 (63.6%) | 45.5% | 66.7% -> 74.6% | 73.0% / 59.2% | 66.9% -> 77.1% | 62.0% -> 78.9% | 80.6% / 61.3% |
| `cloNIDine` vs `clonazePAM` | 6 (40.0%) | 60.0% | 64.5% -> 72.4% | 85.6% / 58.9% | 47.5% -> 63.8% | 59.1% -> 72.0% | 84.9% / 58.3% |
| `buPROPion` vs `busPIRone` | 5 (44.4%) | 11.1% | 70.7% -> 73.1% | 87.4% / 56.0% | 58.4% -> 53.3% | 61.7% -> 68.3% | 81.1% / 51.9% |
| `dopAMINE` vs `dobutAMINE` | 3 (70.0%) | 40.0% | 61.2% -> 67.4% | 65.4% / 53.4% | 58.0% -> 62.7% | 51.4% -> 69.1% | 64.7% / 54.2% |
| `HYDROmorphone` vs `morphine` | 6 (53.8%) | 76.9% | 81.3% -> 87.0% | 91.7% / 76.9% | 79.6% -> 80.8% | 79.6% -> 85.8% | 89.8% / 76.5% |
| `chlorproMAZINE` vs `chlorproPAMIDE` | 3 (78.6%) | 0.0% | 46.3% -> 38.4% | 62.1% / 29.1% | 21.1% -> 24.4% | 37.5% -> 48.8% | 73.4% / 35.9% |
| **Mean (10 pairs)** | **61.5% sim** | **35.8%** | **59.7% -> 66.9%** | **79.8% / 54.1%** | **47.5% -> 56.7%** | **54.9% -> 68.6%** | **80.8% / 54.8%** |

## 3. Confusable Character & Bigram Matrix (64 px / 16 px / 3 px Blur)

| Pair | `PocketGull-Regular` (64 / 16 / Blur3) | `PocketGullMono-Regular` (64 / 16 / Blur3) | `Arial` (64 / 16 / Blur3) |
| :--- | :---: | :---: | :---: |
| `0` vs `O` | 73.6% / 66.6% / 61.3% | 31.5% / 49.3% / 26.5% | 73.5% / 75.3% / 62.1% |
| `l` vs `1` | 95.6% / 91.9% / 89.7% | 41.3% / 68.0% / 28.6% | 97.5% / 96.4% / 93.0% |
| `I` vs `l` | 66.6% / 73.8% / 47.7% | 39.5% / 68.8% / 26.6% | 52.7% / 52.7% / 37.6% |
| `I` vs `1` | 87.5% / 83.8% / 78.4% | 48.5% / 24.0% / 32.3% | 95.3% / 95.0% / 89.2% |
| `rn` vs `m` | 70.9% / 69.8% / 51.1% | 81.7% / 74.4% / 72.2% | 37.7% / 23.7% / 23.8% |

## 4. Key Engineering Findings & Design Levers
- **Lowercase under 3 px blur (10 pairs):** `PocketGull-Regular` leads `Arial` (**46.4%** vs **40.7%**).
- **Tall-Man under 3 px blur & segment-only (10 pairs):** `PocketGull-Regular` and `Arial` are nearly tied (**54.1%** vs **54.8%** blur; **79.8%** vs **80.8%** seg-only).
- **Why `chlorproMAZINE`/`chlorproPAMIDE` drops `-7.9 pp` in `PocketGull-Regular`:** lowercase width delta is `-10.0 px`, whereas Tall-Man `MAZINE` and `PAMIDE` sum to the exact same advance width (`+0.0 px`), snapping the trailing `E` back into alignment. Additionally, `PocketGull-Regular` has a higher x-height (`0.536`, `cap/x=1.33`) than `Arial` (`0.519`, `cap/x=1.38`), reducing the vertical step of capitals.
- **Why `PocketGullMono` scores lower on `0/O` and `l/1`:** fixed 38.0 px advance width causes shared cell/oval overlap in raw IoU; topological cues like the diagonal slash inside `0` occupy few pixels despite high visual salience.
- **Why `vinBLAStine`/`vinCRIStine` and `chlorproMAZINE`/`chlorproPAMIDE` show `0.0%` case-envelope delta:** both words capitalize identical character positions.
- **Actionable `v4.x` lever:** for high-alert Tall-Man rendering (`ss03`), pair casing with a modest weight/stroke step or UI pill/color contrast rather than relying on horizontal width shifts or raw cap height alone.
- Previous versions cited unverified heuristics (`38.4%` vs `84.8%`, `72.84%`, `"(SAFE)"`, `"Grade A+"`), now retired and replaced by `scripts/audit_lasa_optical_metrics.py`.
