# PocketGullFont — Apple Swift Package (v4.0.0)

Zero-dependency Swift Package wrapping the authoritative **PocketGull v4.0.0** clinical superfamily (`SIL OFL 1.1`, zero Reserved Font Names) for **iOS 15+, iPadOS 15+, macOS 12+, watchOS 8+, tvOS 15+, and visionOS 1+**.

---

## Products

| Library Product | Bundled TrueType Cuts | Approx. Footprint | Recommended Target |
| :--- | :--- | :---: | :--- |
| **`PocketGullFont`** | `Regular`, `Bold`, `Micro`, `Mono`, **`VF` (16-axis)** | `~26.0 MB` | iOS, iPadOS, macOS, visionOS clinical & reading apps |
| **`PocketGullClinicalCore`** | `Regular`, `Bold`, `Micro`, `Mono` *(static only)* | `~8.5 MB` | **watchOS**, **WidgetKit** extensions (`30 MB` cap), App Clips |

---

## Quickstart (SwiftUI)

Fonts auto-register lazily with CoreText on first use (no boilerplate required in `App.init()`). You may optionally call `try PocketGullFont.registerFonts()` at startup to surface missing resource errors eagerly.

```swift
import SwiftUI
import PocketGullFont

struct MedicationRowView: View {
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            // 1. Default ISMP disambiguation (zero, cv08, cv05, ss02, cv11, tnum) + Dynamic Type
            Text("Cisplatin 100 mg IV · IL-6 Panel")
                .pocketGullClinical(.regular, textStyle: .body)

            // 2. Fixed 600 UPM tabular telemetry (zero column shear on Apple Watch / ICU panels)
            Text("HR 072 bpm | SpO2 99% | QTc 410 ms")
                .pocketGullTelemetry(textStyle: .callout)

            // 3. Apple Vision Pro spatial glass anti-shimmer preset (16-axis VF)
            Text("Discharge Summary · Room 402")
                .pocketGullSpatialGlass(textStyle: .headline)

            // 4. Pediatric healing sanctuary (Philocardia heart tittles at 0.000 CLS)
            Text("Time for your afternoon check-in!")
                .pocketGullPediatric(.regular, textStyle: .subheadline)
        }
    }
}
```

---

## Live CoreText Verification (macOS / Xcode)

Before syncing binaries or after updating `fonts/ttf/`, regenerate the bundled resources from the single authoritative root:

```bash
python distribution/apple/build_apple_bundle.py
```

Then run the native CoreText XCTest suite on macOS:

```bash
cd distribution/apple/swift
swift test
```

> **Scope Boundary (Negative Space Invariant)**: PocketGull provides passive optometric legibility only (non-SaMD)—never substituting for Barcode Medication Administration (BCMA), pharmacist verification, Tall Man Lettering protocols, or certified human Deaf interpreters, with zero network telemetry. `PocketGullUnicodeGuard` leaves legitimate Apple Arabic/Hebrew `U+2066`–`U+2069` BiDi isolates untouched by default (`includeBiDiIsolates = false`).
