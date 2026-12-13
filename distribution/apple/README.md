# PocketGull v4.0.1 — Apple Ecosystem Distribution (`iOS`, `iPadOS`, `macOS`, `watchOS`, `visionOS`)

Native Apple packaging, configuration profiles, executive technical dossier, and CoreText verification artifacts for the **PocketGull Font Superfamily** (`SIL OFL 1.1`, zero Reserved Font Names).

---

## Contents

| Artifact | Purpose |
| :--- | :--- |
| [`swift/`](swift/) | Zero-dependency Swift Package (`PocketGullFont` + watchOS/WidgetKit lean `PocketGullClinicalCore`) with CoreText auto-registration, 16-axis `PocketGull-VF` API, Dynamic Type SwiftUI modifiers (`.pocketGullClinical()`), and XCTest CoreText suite. |
| [`PocketGull.mobileconfig`](PocketGull.mobileconfig) | One-tap Apple `com.apple.font` Configuration Profile (`17.94 MiB`) installing `PocketGull-Regular` (`16,477` glyphs), `PocketGull-Bold` (`16,477` glyphs), `PocketGull-Micro`, and `PocketGullMono-Regular` system-wide for Pages, Keynote, Mail, Safari, and MDM fleets. |
| [`build_apple_bundle.py`](build_apple_bundle.py) | Deterministic SSOT packager reading `package.json`, enforcing zero-VM & `loca` alignment gates against `fonts/ttf/`, syncing SPM resources, and emitting validated `.mobileconfig` profiles + [`apple-bundle-manifest.json`](apple-bundle-manifest.json). |
| [`APPLE_ACCESSIBILITY_AND_HEALTH_BRIEF.md`](APPLE_ACCESSIBILITY_AND_HEALTH_BRIEF.md) | 1-page non-SaMD technical brief tailored for Apple Accessibility, Health/CareKit, Multilingual Typography, and CoreText teams. |
| [`CORETEXT_XCODE_VERIFICATION_SPEC.md`](CORETEXT_XCODE_VERIFICATION_SPEC.md) | Empirical binary audit of `PocketGull-VF` 16-axis FourCC bounds, Salishan `GPOS` parity, `uni202E.guard` CoreText behavior, and macOS/Xcode verification checklist. |

---

## Installing `PocketGull.mobileconfig` (iPhone, iPad, Vision Pro & MDM)

> [!IMPORTANT]
> **Profile Signing & iOS "Not Verified" Notice**: An unsigned open-source `.mobileconfig` displays an iOS **"Not Verified"** badge during install even though it contains **only** `com.apple.font` payloads (`PayloadRemovalDisallowed = false`, zero network/VPN/MDM control). For hospital, patient, or nurse rollouts, always sign the profile first with your Apple Developer ID or hospital MDM certificate so iOS shows a green **Verified** badge:
> ```bash
> python3 distribution/apple/build_apple_bundle.py --sign-identity "Developer ID Application: Your Org"
> ```

### Single Device (One-Tap AirDrop / Safari)
1. Send [`PocketGull.mobileconfig`](PocketGull.mobileconfig) *(or your signed `PocketGull-Signed.mobileconfig`)* to your iPhone, iPad, or Apple Vision Pro via AirDrop, iCloud Drive, or Safari.
2. Open **Settings → Profile Downloaded** *(or **Settings → General → VPN & Device Management**)* and tap **Install**.
3. Open **Pages**, **Keynote**, **Mail**, or any clinical app—`PocketGull`, `PocketGull Micro`, and `PocketGull Mono` appear immediately in the font picker.

### Hospital & Enterprise MDM (Apple Business Manager / Jamf Pro / Intune)
- **Jamf Pro / Apple Business Manager**: Upload a signed `PocketGull-Signed.mobileconfig` directly as a Custom Configuration Profile (`17.94 MiB`, all 4 static clinical cuts).
- **Microsoft Intune (strict `< 2 MB` XML policy cap)**: Generate an ultra-lean `PocketGullMono-Regular` profile (`1.57 MiB`):
  ```bash
  python distribution/apple/build_apple_bundle.py --mono-only
  ```
- **Manual Cryptographic Signing (macOS)**:
  ```bash
  security cms -S -N "Developer ID Application: PocketGull LLC" \
    -i distribution/apple/PocketGull.mobileconfig \
    -o distribution/apple/PocketGull-Signed.mobileconfig
  ```
- **macOS Desktop Users**: Prefer the Homebrew Cask ([`../homebrew/font-pocketgull.rb`](../homebrew/font-pocketgull.rb)):
  ```bash
  brew install --cask pocketgull-app/tap/font-pocketgull
  ```

---

## Clinical Safety & CDN Compatibility Boundary

- **Non-SaMD Clinical Boundary**: PocketGull provides **passive optometric legibility only**—typography never replaces Barcode Medication Administration (BCMA), pharmacist double-checks, Tall Man Lettering policies, or certified human Deaf interpreters.
- **Zero Breakage for `@4.0.0` CDN Pins**: Public jsDelivr `@4.0.0` pins resolve to the immutable Git tag and stay untouched; `PocketGullMono-Regular` (`600 UPM`) and `PocketGull-VF` default metrics (`opsz=14`, `BRLS=78`) have `0 UPM` drift, while `PocketGull-Micro`’s `'o'` widened by `+18 UPM` (`~0.2 px` at `11 pt`, zero composite shift) to relieve `"ol"` crowding (`Metoprolol`).
