// SPDX-License-Identifier: Apache-2.0
// PocketGullFont — Full 5-Cut Umbrella Target (Regular, Bold, Micro, Mono + 16-Axis Variable Font)

import Foundation
import CoreText
import SwiftUI
@_exported import PocketGullClinicalCore

/// All 16 continuous variation axes verified in `PocketGull-VF.ttf` (`fvar` table, v4.0.0).
public enum PocketGullVariationAxis: String, CaseIterable, Hashable, Sendable {
    /// Weight (`100`–`900`, default `400`).
    case weight = "wght"
    /// Width (`75`–`100`, default `100`).
    case width = "wdth"
    /// Slant (`-10.5`–`0`, default `0`).
    case slant = "slnt"
    /// Optical Size (`6`–`72`, default `14`).
    case opticalSize = "opsz"
    /// Felt Cushion (`0`–`1`, default `0`).
    case feltCushion = "SOFT"
    /// Thermal Bleed Inset (`0`–`1`, default `0`).
    case thermalBleedInset = "THRM"
    /// ETDRS Aperture Dilation (`0`–`1`, default `0`).
    case apertureDilation = "APTR"
    /// ISMP Disambiguation Intensity (`0`–`1`, default `0`).
    case ismpDisambiguation = "SMRN"
    /// Happy & Healing Restorative Tone (`0`–`1`, default `0`).
    case healingTone = "HLNG"
    /// Bionic Fixation Anchor (`0`–`1`, default `0`).
    case bionicFixation = "BION"
    /// Dyslexia Baseline Gravity (`0`–`1`, default `0`).
    case baselineGravity = "GRAV"
    /// Herman Bouma Margin (`0`–`1`, default `0`).
    case boumaMargin = "BOUM"
    /// Chisel Nib Angle (`0`–`45`, default `0`).
    case chiselNibAngle = "CHIS"
    /// Nuqta Anti-Clotting (`0`–`1`, default `0`).
    case nuqtaAntiClotting = "NUQT"
    /// Inuktitut Apex Acuity (`0`–`1`, default `0`).
    case inuktitutApexAcuity = "INUK"
    /// Braille Tactile Elevation (`40`–`96`, default `78`).
    case brailleTactileElevation = "BRLS"

    /// OpenType 32-bit FourCC numeric identifier required by CoreText `kCTFontVariationAttribute`.
    public var fourCC: UInt32 {
        let bytes = Array(rawValue.utf8)
        precondition(bytes.count == 4, "OpenType axis tags must be exactly 4 ASCII bytes.")
        return (UInt32(bytes[0]) << 24)
            | (UInt32(bytes[1]) << 16)
            | (UInt32(bytes[2]) << 8)
            | UInt32(bytes[3])
    }

    /// Valid `(min, default, max)` coordinate bounds verified against `PocketGull-VF.ttf`.
    public var bounds: (min: Double, defaultValue: Double, max: Double) {
        switch self {
        case .weight: return (100, 400, 900)
        case .width: return (75, 100, 100)
        case .slant: return (-10.5, 0, 0)
        case .opticalSize: return (6, 14, 72)
        case .feltCushion, .thermalBleedInset, .apertureDilation,
             .ismpDisambiguation, .healingTone, .bionicFixation,
             .baselineGravity, .boumaMargin, .nuqtaAntiClotting,
             .inuktitutApexAcuity:
            return (0, 0, 1)
        case .chiselNibAngle: return (0, 0, 45)
        case .brailleTactileElevation: return (40, 78, 96)
        }
    }

    /// Clamps an arbitrary user coordinate safely within the axis's `fvar` bounds.
    public func clamped(_ value: Double) -> Double {
        let range = bounds
        return min(max(value, range.min), range.max)
    }
}

/// Primary entry point for the full 5-cut `PocketGullFont` Apple package
/// (`PocketGull-Regular`, `PocketGull-Bold`, `PocketGull-Micro`, `PocketGullMono-Regular`, `PocketGull-VF`).
public enum PocketGullFont {
    /// Semantic version matching root `package.json` SSOT (`4.0.1`).
    public static let version = "4.0.1"

    /// Exact PostScript name (`nameID 6`) for the 16-axis variable master.
    public static let variablePostScriptName = "PocketGull-VF"

    /// Registers all 5 bundled cuts (`Regular`, `Bold`, `Micro`, `Mono`, and `VF`) with CoreText.
    /// Idempotent and thread-safe; also invoked automatically on first font creation.
    @discardableResult
    public static func registerFonts() throws -> [URL] {
        var urls = try PocketGullCoreRegistry.registerCoreFonts()
        guard let vfURL = Bundle.module.url(forResource: variablePostScriptName, withExtension: "ttf") else {
            throw PocketGullRegistrationError.resourceMissing(variablePostScriptName)
        }
        try PocketGullCoreRegistry.registerFont(at: vfURL)
        urls.append(vfURL)
        return urls
    }

    /// Silent one-time registration helper for SwiftUI views and previews.
    public static func ensureRegistered() {
        _ = try? registerFonts()
    }

    /// Builds a CoreText `CTFont` from `PocketGull-VF` with clamped 16-axis coordinates and clinical features.
    public static func variableCTFont(
        size: CGFloat = 17,
        axes: [PocketGullVariationAxis: Double] = [:],
        preset: PocketGullFeaturePreset = .ismpClinical
    ) -> CTFont {
        ensureRegistered()
        var variationDict: [CFNumber: CFNumber] = [:]
        for (axis, rawValue) in axes {
            let key = NSNumber(value: axis.fourCC) as CFNumber
            let val = NSNumber(value: axis.clamped(rawValue)) as CFNumber
            variationDict[key] = val
        }
        return PocketGullCoreRegistry.makeCTFont(
            postScriptName: variablePostScriptName,
            size: size,
            preset: preset,
            variations: variationDict
        )
    }
}

/// SwiftUI modifier applying the 16-axis `PocketGull-VF` variable font with Dynamic Type scaling.
public struct PocketGullVariableModifier: ViewModifier {
    private let axes: [PocketGullVariationAxis: Double]
    private let preset: PocketGullFeaturePreset
    private let syncOpticalSize: Bool
    @ScaledMetric private var scaledSize: CGFloat

    public init(
        axes: [PocketGullVariationAxis: Double] = [:],
        textStyle: Font.TextStyle = .body,
        size: CGFloat? = nil,
        preset: PocketGullFeaturePreset = .ismpClinical,
        syncOpticalSize: Bool = true
    ) {
        self.axes = axes
        self.preset = preset
        self.syncOpticalSize = syncOpticalSize
        let resolvedSize = size ?? PocketGullDynamicMetrics.basePointSize(for: textStyle)
        self._scaledSize = ScaledMetric(wrappedValue: resolvedSize, relativeTo: textStyle)
    }

    public func body(content: Content) -> some View {
        var resolvedAxes = axes
        if syncOpticalSize && resolvedAxes[.opticalSize] == nil {
            resolvedAxes[.opticalSize] = Double(scaledSize)
        }
        let ctFont = PocketGullFont.variableCTFont(size: scaledSize, axes: resolvedAxes, preset: preset)
        return content.font(PocketGullDynamicMetrics.swiftUIFont(from: ctFont))
    }
}

public extension View {
    /// Applies the 16-axis `PocketGull-VF` variable font with Dynamic Type scaling,
    /// automatic optical-size (`opsz`) synchronization, and ISMP clinical OpenType features.
    func pocketGullVariable(
        axes: [PocketGullVariationAxis: Double] = [:],
        textStyle: Font.TextStyle = .body,
        size: CGFloat? = nil,
        preset: PocketGullFeaturePreset = .ismpClinical,
        syncOpticalSize: Bool = true
    ) -> some View {
        modifier(
            PocketGullVariableModifier(
                axes: axes,
                textStyle: textStyle,
                size: size,
                preset: preset,
                syncOpticalSize: syncOpticalSize
            )
        )
    }

    /// Preset for Apple Vision Pro translucent glass panels: increases weight, ETDRS aperture dilation,
    /// and ISMP disambiguation to resist spatial foveated shimmer.
    func pocketGullSpatialGlass(
        textStyle: Font.TextStyle = .body,
        size: CGFloat? = nil
    ) -> some View {
        pocketGullVariable(
            axes: [
                .weight: 500,
                .apertureDilation: 0.75,
                .ismpDisambiguation: 1.0,
                .boumaMargin: 0.35
            ],
            textStyle: textStyle,
            size: size,
            preset: .ismpClinical
        )
    }
}
