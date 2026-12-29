# WHO Rural & Satellite Bandwidth Webfont Benchmarks
**Source Script:** `scripts/audit_lasa_optical_metrics.py` (`documentation/research/lasa_optical_metrics.json`)  
**Measured Binaries:** On-disk `v4.000` TTF & WOFF2 files (theoretical raw payload transfer time at 64 kbps / 384 kbps, excluding TLS/TCP handshake and HTTP overhead).

---

## 1. The Low-Bandwidth Constraint
Field clinics over geostationary satellite (VSAT) or 2G/3G cellular uplinks are sensitive to font transfer size. Serving an un-subsetted multi-script variable font directly to low-bandwidth clients delays first text paint; subsetting to regional `unicode-range` experts reduces payload dramatically.

## 2. Measured `v4.000` Full-Binary Asset Sizes & Transfer Estimates

| Asset Cut | Raw TrueType Size | Brotli WOFF2 Size | 2G (64 kbps) | 3G (384 kbps) | Deployment Note |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **PocketGullMono-Regular** | 1,145,792 B | **401,108 B (391.7 KB)** | **50.14 s** | **8.36 s** | Preferred full-binary telemetry cut |
| **PocketGull-Regular** | 4,676,736 B | **1,313,384 B (1282.6 KB)** | **164.17 s** | **27.36 s** | Full multi-script static regular |
| **PocketGull-VF** | 19,371,708 B | **7,598,048 B (7420.0 KB)** | 949.76 s | 158.29 s | Desktop / edge-cached workstation |

### Recommendation
Use regional `unicode-range` WOFF2 subsets (not the full multi-script binaries above) for 2G/3G first load. Where a single un-subsetted binary is required, `PocketGullMono-Regular.woff2` (**391.7 KB**) is the smallest full `v4.000` asset.
