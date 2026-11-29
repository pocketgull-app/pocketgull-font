// SPDX-License-Identifier: Apache-2.0
// PocketGull Clinical Core — Cut Definitions, OpenType Features & CoreText Registration

import Foundation
import CoreText
import CoreGraphics

/// Static production cuts bundled inside `PocketGullClinicalCore` (v4.0.0, SIL OFL 1.1).
public enum PocketGullCut: String, CaseIterable, Sendable {
    /// Humanist clinical UI sans-serif (`PocketGull-Regular.ttf`, 8,229 glyphs).
    case regular = "PocketGull-Regular"
    /// High-acuity clinical display & Bionic fixation anchors (`PocketGull-Bold.ttf`, 8,229 glyphs).
    case bold = "PocketGull-Bold"
    /// Optical micro-size cut tuned for Apple Watch, dosage labels, and low-vision badges (`PocketGull-Micro.ttf`, 8,549 glyphs).
    case micro = "PocketGull-Micro"
    /// Strict 600 UPM fixed-pitch monospace for ICU telemetry, box drawing, and Xcode (`PocketGullMono-Regular.ttf`, 6,870 glyphs).
    case mono = "PocketGullMono-Regular"

    /// Exact PostScript name (`nameID 6`) verified against production v4.0.0 binaries.
    public var postScriptName: String { rawValue }

    /// Bundled TrueType filename without extension.
    public var resourceName: String { rawValue }

    /// True when the cut enforces the strict 600 UPM fixed-pitch invariant (`post.isFixedPitch == 1`).
    public var isFixedPitch: Bool { self == .mono }
}

/// Verified OpenType GSUB feature tags supported by PocketGull v4.0.0 in CoreText.
public enum PocketGullOpenTypeFeature: String, CaseIterable, Hashable, Sendable {
    /// Slashed zero (`0̸` vs `O`) — eliminates 10-fold dosage errors.
    case slashedZero = "zero"
    /// Character variant alias for slashed zero (`0̸`).
    case slashedZeroAlt = "cv08"
    /// Curved outward terminal foot on lowercase `l` (`1` vs `l` vs `I`).
    case curvedLowercaseL = "cv05"
    /// Bilobe horizontal serifs on capital `I` (`IL-6`, `IgA`).
    case serifedCapitalI = "ss02"
    /// Crossbar slashed `Z` / `z` (`2` vs `Z`). Available on Regular, Bold, and Mono.
    case barredZ = "cv11"
    /// Tabular fixed-width numerals for vertical column alignment without horizontal jitter.
    case tabularNumerals = "tnum"
    /// Philocardia heart tittles on `i` and `j` at 0.000 CLS (stem bit-identical to base).
    case philocardiaHeartTittles = "cv09"
    /// Extended Philocardia heart punctuation (`i`, `j`, `!`, `?`, `¡`, `¿`).
    case philocardiaHeartPunctuation = "ss07"

    /// CoreText `kCTFontFeatureSettingsAttribute` dictionary entry (`CTFeatureOpenTypeTag` / `CTFeatureOpenTypeValue`).
    public var coreTextDictionary: [CFString: Any] {
        [
            kCTFontOpenTypeFeatureTag: rawValue as CFString,
            kCTFontOpenTypeFeatureValue: 1 as CFNumber
        ]
    }
}

/// Curated OpenType clinical presets mapping directly to PocketGull's CSS recipes.
public struct PocketGullFeaturePreset: Hashable, Sendable {
    public let features: [PocketGullOpenTypeFeature]

    public init(features: [PocketGullOpenTypeFeature]) {
        self.features = features
    }

    /// Base cmap rendering without extra GSUB toggles (base cmap already disambiguates key glyphs).
    public static let standard = PocketGullFeaturePreset(features: [])

    /// ISMP bedside EHR & prescription dosage clarity (`zero`, `cv08`, `cv05`, `ss02`, `cv11`, `tnum`).
    public static let ismpClinical = PocketGullFeaturePreset(features: [
        .slashedZero,
        .slashedZeroAlt,
        .curvedLowercaseL,
        .serifedCapitalI,
        .barredZ,
        .tabularNumerals
    ])

    /// ICU telemetry & diagnostic terminal preset (`zero`, `cv08`, `cv11`, `tnum`).
    public static let telemetryMono = PocketGullFeaturePreset(features: [
        .slashedZero,
        .slashedZeroAlt,
        .barredZ,
        .tabularNumerals
    ])

    /// Pediatric & bedside healing sanctuary preset (ISMP safety + Philocardia heart tittles at 0.000 CLS).
    public static let pediatricSanctuary = PocketGullFeaturePreset(features: [
        .slashedZero,
        .slashedZeroAlt,
        .curvedLowercaseL,
        .serifedCapitalI,
        .philocardiaHeartTittles,
        .philocardiaHeartPunctuation
    ])

    /// Converts preset features into the array expected by `kCTFontFeatureSettingsAttribute`.
    public var coreTextFeatureSettings: [[CFString: Any]] {
        features.map(\.coreTextDictionary)
    }
}

/// Errors raised when registering bundled PocketGull TrueType resources with CoreText.
public enum PocketGullRegistrationError: Error, LocalizedError {
    case resourceMissing(String)
    case dataProviderFailed(URL)
    case cgFontCreationFailed(URL)
    case coreTextRegistrationFailed(URL, String)

    public var errorDescription: String? {
        switch self {
        case .resourceMissing(let name):
            return "PocketGull font resource '\(name).ttf' was not found in the Swift Package resource bundle."
        case .dataProviderFailed(let url):
            return "Failed to initialize CGDataProvider for font at \(url.lastPathComponent)."
        case .cgFontCreationFailed(let url):
            return "Failed to decode CGFont from \(url.lastPathComponent)."
        case .coreTextRegistrationFailed(let url, let message):
            return "CoreText failed to register \(url.lastPathComponent): \(message)"
        }
    }
}

/// Thread-safe, idempotent CoreText font registration manager for Apple platforms.
///
/// Uses `CTFontManagerRegisterFontsForURL(_:_:_:)` as the modern non-deprecated default across
/// iOS 15+, macOS 12+, watchOS 8+, tvOS 15+, and visionOS 1+, with an explicit
/// `registerGraphicsFont(from:)` helper for workflows requiring `CTFontManagerRegisterGraphicsFont`.
public enum PocketGullCoreRegistry {
    private static let lock = NSLock()
    private static var registeredURLs: Set<URL> = []

    /// Registers all 4 static clinical cuts (`Regular`, `Bold`, `Micro`, `Mono`) for the current process.
    /// Safe to invoke multiple times (including inside Xcode SwiftUI `#Preview` blocks).
    @discardableResult
    public static func registerCoreFonts() throws -> [URL] {
        var registered: [URL] = []
        for cut in PocketGullCut.allCases {
            guard let url = Bundle.module.url(forResource: cut.resourceName, withExtension: "ttf") else {
                throw PocketGullRegistrationError.resourceMissing(cut.resourceName)
            }
            try registerFont(at: url)
            registered.append(url)
        }
        return registered
    }

    /// Registers a single `.ttf` font URL in `.process` scope, ignoring `alreadyRegistered` errors.
    public static func registerFont(at url: URL) throws {
        lock.lock()
        defer { lock.unlock() }

        if registeredURLs.contains(url) {
            return
        }

        var cfError: Unmanaged<CFError>?
        let success = CTFontManagerRegisterFontsForURL(url as CFURL, .process, &cfError)
        if !success {
            if let error = cfError?.takeRetainedValue() {
                let code = CFErrorGetCode(error)
                // CTFontManagerError.alreadyRegistered == 105 (safe in SwiftUI Previews / hot reloads)
                if code != CTFontManagerError.alreadyRegistered.rawValue {
                    throw PocketGullRegistrationError.coreTextRegistrationFailed(
                        url,
                        CFErrorCopyDescription(error) as String? ?? "CoreText error \(code)"
                    )
                }
            }
        }
        registeredURLs.insert(url)
    }

    /// Registers a font directly from memory via `CGDataProvider` + `CGFont` + `CTFontManagerRegisterGraphicsFont`.
    /// Useful for in-memory or custom bundle loaders on earlier OS deployment targets.
    @available(iOS, introduced: 15.0, deprecated: 18.0, message: "Prefer registerFont(at:) using CTFontManagerRegisterFontsForURL on iOS 18+.")
    @available(macOS, introduced: 12.0, deprecated: 15.0, message: "Prefer registerFont(at:) using CTFontManagerRegisterFontsForURL on macOS 15+.")
    @available(watchOS, introduced: 8.0, deprecated: 11.0, message: "Prefer registerFont(at:) using CTFontManagerRegisterFontsForURL on watchOS 11+.")
    @available(tvOS, introduced: 15.0, deprecated: 18.0, message: "Prefer registerFont(at:) using CTFontManagerRegisterFontsForURL on tvOS 18+.")
    @available(visionOS, introduced: 1.0, deprecated: 2.0, message: "Prefer registerFont(at:) using CTFontManagerRegisterFontsForURL on visionOS 2+.")
    public static func registerGraphicsFont(from url: URL) throws {
        lock.lock()
        defer { lock.unlock() }

        if registeredURLs.contains(url) {
            return
        }

        guard let provider = CGDataProvider(url: url as CFURL) else {
            throw PocketGullRegistrationError.dataProviderFailed(url)
        }
        guard let cgFont = CGFont(provider) else {
            throw PocketGullRegistrationError.cgFontCreationFailed(url)
        }

        var cfError: Unmanaged<CFError>?
        let success = CTFontManagerRegisterGraphicsFont(cgFont, &cfError)
        if !success {
            if let error = cfError?.takeRetainedValue() {
                let code = CFErrorGetCode(error)
                if code != CTFontManagerError.alreadyRegistered.rawValue {
                    throw PocketGullRegistrationError.coreTextRegistrationFailed(
                        url,
                        CFErrorCopyDescription(error) as String? ?? "CoreText error \(code)"
                    )
                }
            }
        }
        registeredURLs.insert(url)
    }

    /// Ensures core fonts are registered silently on first access (zero-boilerplate auto-registration).
    public static func ensureCoreRegistered() {
        _ = try? registerCoreFonts()
    }

    /// Creates a `CTFont` configured with exact OpenType feature settings (`zero`, `cv05`, `cv08`, `ss02`, `cv11`, `tnum`, etc.).
    public static func ctFont(
        cut: PocketGullCut = .regular,
        size: CGFloat = 17,
        preset: PocketGullFeaturePreset = .ismpClinical
    ) -> CTFont {
        ensureCoreRegistered()
        return makeCTFont(postScriptName: cut.postScriptName, size: size, preset: preset, variations: nil)
    }

    /// Low-level CoreText descriptor builder shared across static and variable PocketGull cuts.
    public static func makeCTFont(
        postScriptName: String,
        size: CGFloat,
        preset: PocketGullFeaturePreset,
        variations: [CFNumber: CFNumber]?
    ) -> CTFont {
        var attributes: [CFString: Any] = [
            kCTFontNameAttribute: postScriptName as CFString
        ]
        if !preset.features.isEmpty {
            attributes[kCTFontFeatureSettingsAttribute] = preset.coreTextFeatureSettings as CFArray
        }
        if let variations, !variations.isEmpty {
            attributes[kCTFontVariationAttribute] = variations as CFDictionary
        }
        let descriptor = CTFontDescriptorCreateWithAttributes(attributes as CFDictionary)
        return CTFontCreateWithFontDescriptor(descriptor, size, nil)
    }
}
