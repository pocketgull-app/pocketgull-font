# NIH RxNorm & FDA Look-Alike / Sound-Alike (LASA) Optical Collision Audit
**Source Script:** `scripts/audit_lasa_optical_metrics.py` (`documentation/research/lasa_optical_metrics.json`)  
**Measured Fonts:** `PocketGull-Regular.ttf` (v4.000, 8,319 codepoints), `PocketGullMono-Regular.ttf` (v4.000, 6,617 codepoints), and `Arial` (Windows system baseline)  
**Scope:** Exploratory typographic & raster-ink diagnostics only (not human-factors validation or SaMD efficacy evidence).

---

## 1. Purpose & Limitations
Look-alike / sound-alike (LASA) medication pairs pose known dispensing risks in clinical workflows. Distinctive glyph shapes (`0` with slash, curved `l`, serifed `I`, distinct `rn`/`m`) and ISMP Tall-Man casing can support legibility, **but typography alone does not prevent medication errors** and does not replace barcode scanning, independent verification, or controlled human-factors trials.

## 2. 10-Pair String & Rendered-Ink Matrix (64 px, Baseline-Aligned)
**Metrics reported** (all reproducible via `python scripts/audit_lasa_optical_metrics.py`):
- **Lowercase Lev. Dist / Sim.**: exact Levenshtein distance on lowercased strings.
- **Case-Env. Delta**: `(|L_A - L_B| + positional upper/lower mismatches) / max(L_A, L_B) * 100%`.
- **Ink Divergence (`1 - IoU`)**: complement of baseline-aligned weighted Jaccard overlap across normalized `[0, 1]` grayscale bitmaps. Higher values indicate less pixel overlap (not a direct measure of human error rate).

| Drug Pair (Tall-Man) | Clinical Category | Lev. Dist (lc) | Case-Env. Delta | `PocketGull-Regular` (lc → TM) | `PocketGullMono-Regular` (lc → TM) | `Arial` (lc → TM) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `vinBLAStine` vs `vinCRIStine` | Oncology / Cytotoxic | 3 (72.7% sim) | 0.0% | 64.5% → 66.8% | 25.3% → 32.2% | 58.5% → 67.3% |
| `hydrOXYzine` vs `hydrALAZINE` | Antihistamine vs Antihypertensive | 3 (72.7% sim) | 36.4% | 53.8% → 61.5% | 27.0% → 53.2% | 48.0% → 65.7% |
| `predniSONE` vs `prednisoLONE` | Corticosteroid | 2 (83.3% sim) | 33.3% | 30.2% → 54.3% | 30.8% → 46.4% | 30.7% → 59.8% |
| `ceFAZolin` vs `cefTRIAXone` | Cephalosporin | 7 (36.4% sim) | 54.5% | 57.4% → 73.8% | 60.9% → 73.0% | 60.6% → 70.7% |
| `EPINEPHrine` vs `ePHEDrine` | Vasopressor / Resuscitation | 4 (63.6% sim) | 45.5% | 66.7% → 74.6% | 66.9% → 77.1% | 62.0% → 78.9% |
| `cloNIDine` vs `clonazePAM` | Alpha-2 Agonist vs Benzodiazepine | 6 (40.0% sim) | 60.0% | 64.5% → 72.4% | 47.5% → 63.8% | 59.1% → 72.0% |
| `buPROPion` vs `busPIRone` | Antidepressant vs Anxiolytic | 5 (44.4% sim) | 11.1% | 70.7% → 73.1% | 58.4% → 53.3% | 61.7% → 68.3% |
| `dopAMINE` vs `dobutAMINE` | Inotrope / Vasopressor | 3 (70.0% sim) | 40.0% | 61.2% → 67.4% | 58.0% → 62.7% | 51.4% → 69.1% |
| `HYDROmorphone` vs `morphine` | High-Alert Opioid | 6 (53.8% sim) | 76.9% | 81.3% → 87.0% | 79.6% → 80.8% | 79.6% → 85.8% |
| `chlorproMAZINE` vs `chlorproPAMIDE` | Antipsychotic vs Antidiabetic | 3 (78.6% sim) | 0.0% | 46.3% → 38.4% | 21.1% → 24.4% | 37.5% → 48.8% |
| **Mean (10 pairs)** | — | **61.5% sim** | **35.8%** | **59.7% → 66.9% (+7.3 pp)** | **47.5% → 56.7% (+9.1 pp)** | **54.9% → 68.6% (+13.7 pp)** |

*(Note that `vinBLAStine`/`vinCRIStine` and `chlorproMAZINE`/`chlorproPAMIDE` have `0.0%` case-envelope delta because both capitalize identical character positions. Also note `buPROPion`/`busPIRone` drops `-5.1 pp` in `PocketGullMono-Regular` under Tall-Man casing.)*

## 3. Confusable Character & Bigram Matrix (64 px / 16 px Ink Divergence)

| Confusable Pair | `PocketGull-Regular` (64 px / 16 px) | `PocketGullMono-Regular` (64 px / 16 px) | `Arial` (64 px / 16 px) |
| :--- | :---: | :---: | :---: |
| `I` vs `l` | **66.6% / 73.8%** | 39.5% / 68.8% | 52.7% / 52.7% |
| `rn` vs `m` | **70.9% / 69.8%** | **81.7% / 74.4%** | 37.7% / 23.7% |
| `l` vs `1` | 95.6% / 91.9% | 41.3% / 68.0% | 97.5% / 96.4% |
| `I` vs `1` | 87.5% / 83.8% | 48.5% / 24.0% | 95.3% / 95.0% |
| `0` vs `O` | 73.6% / 66.6% | 31.5% / 49.3% | 73.5% / 75.3% |

## 4. Key Takeaways
- Tall-Man casing increases mean rendered ink divergence across all three tested fonts (`+7.3 pp` to `+13.7 pp`).
- `PocketGull-Regular` shows higher ink divergence than `Arial` on **lowercase full-word pairs** (`59.7%` vs `54.9%`), **`I` vs `l`** (`+13.9` to `+21.1 pp`), and **`rn` vs `m`** (`+33.2` to `+46.1 pp`).
- On **full-word Tall-Man pairs**, `Arial` measures slightly higher in raw pixel divergence (`68.6%` vs `66.9%`), illustrating why raw pixel IoU alone should never be cited as proof of superior clinical safety without human-factors testing.
- Previous versions of this document cited unverified string heuristics (`38.4%` vs `84.8%`, `72.84%`, `"(SAFE)"`, `"Grade A+"`), which have been retired and replaced by the reproducible script above.
