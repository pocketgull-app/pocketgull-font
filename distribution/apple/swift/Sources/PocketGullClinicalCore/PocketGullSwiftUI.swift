// SPDX-License-Identifier: Apache-2.0
// PocketGull Clinical Core — SwiftUI Modifiers, Dynamic Type Scaling & Unicode Guard Scanner

import Foundation
import CoreText
import SwiftUI

/// Maps `SwiftUI.Font.TextStyle` to Apple Human Interface Guidelines baseline point sizes
/// so `@ScaledMetric(relativeTo:)` scales PocketGull smoothly across Dynamic Type (`xSmall`–`AX5`).
public enum PocketGullDynamicMetrics {
    public static func basePointSize(for textStyle: Font.TextStyle) -> CGFloat {
        switch textStyle {
        #if os(visionOS)
        case .extraLargeTitle: return 36
        case .extraLargeTitle2: return 28
        #endif
        case .largeTitle: return 34
        case .title: return 28
        case .title2: return 22
        case .title3: return 20
        case .headline: return 17
        case .subheadline: return 15
        case .body: return 17
        case .callout: return 16
        case .footnote: return 13
        case .caption: return 12
        case .caption2: return 11
        @unknown default: return 17
        }
    }

    /// Converts a CoreText `CTFont` (preserving all `kCTFontFeatureSettingsAttribute` and `kCTFontVariationAttribute` tags)
    /// into a native `SwiftUI.Font` across iOS, iPadOS, macOS, watchOS, tvOS, and visionOS.
    public static func swiftUIFont(from ctFont: CTFont) -> Font {
        Font(ctFont)
    }
}

/// SwiftUI modifier applying a PocketGull static clinical cut with OpenType ISMP features
/// and automatic Apple Dynamic Type scaling across iOS, iPadOS, macOS, watchOS, tvOS, and visionOS.
public struct PocketGullClinicalModifier: ViewModifier {
    private let cut: PocketGullCut
    private let preset: PocketGullFeaturePreset
    @ScaledMetric private var scaledSize: CGFloat

    public init(
        cut: PocketGullCut = .regular,
        textStyle: Font.TextStyle = .body,
        size: CGFloat? = nil,
        preset: PocketGullFeaturePreset = .ismpClinical
    ) {
        self.cut = cut
        self.preset = preset
        let resolvedSize = size ?? PocketGullDynamicMetrics.basePointSize(for: textStyle)
        self._scaledSize = ScaledMetric(wrappedValue: resolvedSize, relativeTo: textStyle)
    }

    public func body(content: Content) -> some View {
        let ctFont = PocketGullCoreRegistry.ctFont(cut: cut, size: scaledSize, preset: preset)
        return content.font(PocketGullDynamicMetrics.swiftUIFont(from: ctFont))
    }
}

public extension View {
    /// Applies PocketGull with ISMP clinical disambiguation (`zero`, `cv08`, `cv05`, `ss02`, `cv11`, `tnum`)
    /// and automatic Apple Dynamic Type scaling.
    ///
    /// > Important: Passive optometric clarity only (non-SaMD). Typography never replaces Barcode
    /// > Medication Administration (BCMA), pharmacist verification, Tall Man Lettering protocols, or
    /// > certified human Deaf interpreters.
    ///
    /// - Parameters:
    ///   - cut: Static PocketGull cut (`.regular`, `.bold`, `.micro`, or `.mono`). Defaults to `.regular`.
    ///   - textStyle: Dynamic Type semantic text style for accessibility scaling. Defaults to `.body`.
    ///   - size: Optional explicit base point size (scaled dynamically relative to `textStyle`).
    ///   - preset: OpenType clinical preset. Defaults to `.ismpClinical`.
    func pocketGullClinical(
        _ cut: PocketGullCut = .regular,
        textStyle: Font.TextStyle = .body,
        size: CGFloat? = nil,
        preset: PocketGullFeaturePreset = .ismpClinical
    ) -> some View {
        modifier(
            PocketGullClinicalModifier(
                cut: cut,
                textStyle: textStyle,
                size: size,
                preset: preset
            )
        )
    }

    /// Applies `PocketGullMono-Regular` (strict 600 UPM fixed pitch) with tabular slashed numerals
    /// for Apple Watch / iPadOS ICU telemetry readouts and zero column shear.
    ///
    /// > Important: Passive legibility only (non-SaMD); never substitutes for validated clinical alarm systems.
    func pocketGullTelemetry(
        textStyle: Font.TextStyle = .callout,
        size: CGFloat? = nil
    ) -> some View {
        modifier(
            PocketGullClinicalModifier(
                cut: .mono,
                textStyle: textStyle,
                size: size,
                preset: .telemetryMono
            )
        )
    }

    /// Applies PocketGull with Philocardia heart tittles (`cv09`, `ss07`) and ISMP disambiguation
    /// for pediatric and low-anxiety bedside reading at 0.000 layout shift.
    ///
    /// > Important: Passive visual comfort only (non-SaMD); underlying Unicode text stays pure ASCII (`i`/`j`).
    func pocketGullPediatric(
        _ cut: PocketGullCut = .regular,
        textStyle: Font.TextStyle = .body,
        size: CGFloat? = nil
    ) -> some View {
        modifier(
            PocketGullClinicalModifier(
                cut: cut,
                textStyle: textStyle,
                size: size,
                preset: .pediatricSanctuary
            )
        )
    }
}

/// Companion utility compensating for Apple CoreText's automatic suppression of `Default_Ignorable_Code_Point`
/// characters (`U+202A`–`U+202E`) during text shaping.
///
/// While `Lo` fake-space fillers (`U+115F`, `U+1160`, `U+3164`, `U+FFA0`) render PocketGull's `[!]` guard
/// badge unconditionally in CoreText, BiDi override characters require host-level inspection to surface visually.
///
/// > Important (Arabic & Hebrew Clinical Safety): By default (`includeBiDiIsolates = false`), legitimate
/// > BiDi Isolate controls (`U+2066`–`U+2069`) emitted by Apple's `NSLocalizedString` for mixed Arabic/Hebrew
/// > patient records are **never** flagged. Pass `includeBiDiIsolates: true` only for strict source-code audits.
public enum PocketGullUnicodeGuard {
    /// Codepoints classified as spoofing/Trojan Source vectors in PocketGull's security specification.
    ///
    /// - Parameters:
    ///   - scalar: Unicode scalar to inspect.
    ///   - includeBiDiIsolates: When `false` (default, safe for Arabic/Hebrew clinical notes), leaves
    ///     `U+2066`–`U+2069` BiDi isolates intact. Set `true` for strict Swift/Xcode source-code review.
    public static func isSpoofingControl(
        _ scalar: Unicode.Scalar,
        includeBiDiIsolates: Bool = false
    ) -> Bool {
        switch scalar.value {
        case 0x202A...0x202E, // BiDi embedding & override (Trojan Source CVE-2021-42574)
             0x2061...0x2064, // Invisible math operators
             0x115F, 0x1160, 0x3164, 0xFFA0: // Hangul / Halfwidth fake-space fillers
            return true
        case 0x2066...0x2069: // BiDi isolates (used legitimately by iOS RTL localization)
            return includeBiDiIsolates
        default:
            return false
        }
    }

    /// Returns all detected spoofing scalars and their scalar offsets in `text`.
    /// Never flags legitimate `U+200C` (ZWNJ) or `U+200D` (ZWJ) joiners used by Arabic, Persian, Indic, or Apple Emoji.
    public static func detectSpoofingScalars(
        in text: String,
        includeBiDiIsolates: Bool = false
    ) -> [(offset: Int, scalar: Unicode.Scalar)] {
        var findings: [(Int, Unicode.Scalar)] = []
        for (idx, scalar) in text.unicodeScalars.enumerated()
            where isSpoofingControl(scalar, includeBiDiIsolates: includeBiDiIsolates) {
            findings.append((idx, scalar))
        }
        return findings
    }

    /// Replaces hidden `Default_Ignorable` BiDi overrides with explicit `[!]` badges before passing
    /// untrusted text into CoreText/SwiftUI labels so clinical orders and Swift code cannot be visually spoofed.
    /// Leaves Arabic/Hebrew `U+2066`–`U+2069` BiDi isolates untouched unless `includeBiDiIsolates: true`.
    public static func materializeHiddenGuards(
        in text: String,
        includeBiDiIsolates: Bool = false
    ) -> String {
        var result = String()
        result.reserveCapacity(text.count)
        for scalar in text.unicodeScalars {
            if isSpoofingControl(scalar, includeBiDiIsolates: includeBiDiIsolates) {
                result.append("[!]")
            } else {
                result.unicodeScalars.append(scalar)
            }
        }
        return result
    }
}
