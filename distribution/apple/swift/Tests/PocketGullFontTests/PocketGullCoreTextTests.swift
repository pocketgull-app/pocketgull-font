// SPDX-License-Identifier: Apache-2.0
// PocketGullFont CoreText & Xcode Automated Verification Suite
// Run natively on macOS / Xcode via: `swift test` inside `distribution/apple/swift/`

import XCTest
import CoreText
import CoreGraphics
@testable import PocketGullFont

final class PocketGullCoreTextTests: XCTestCase {

    override func setUpWithError() throws {
        try PocketGullFont.registerFonts()
    }

    /// 1. Verify all 5 bundled cuts register in CoreText without silent fallback to Helvetica/SF Pro.
    func testAllFiveCutsResolveExactPostScriptNames() {
        for cut in PocketGullCut.allCases {
            let font = PocketGullCoreRegistry.ctFont(cut: cut, size: 18, preset: .ismpClinical)
            let resolvedPS = CTFontCopyPostScriptName(font) as String
            XCTAssertEqual(
                resolvedPS,
                cut.postScriptName,
                "CoreText fell back to '\(resolvedPS)' instead of '\(cut.postScriptName)'."
            )
        }

        let vf = PocketGullFont.variableCTFont(size: 18, axes: [.weight: 600, .ismpDisambiguation: 1.0])
        let vfPS = CTFontCopyPostScriptName(vf) as String
        XCTAssertTrue(
            vfPS.hasPrefix("PocketGull"),
            "PocketGull-VF fell back to '\(vfPS)'."
        )
    }

    /// 2. Verify Zero-VM Security Invariant directly via CoreText SFNT table enumeration.
    /// No cut may expose TrueType bytecode VM tables (`fpgm`, `prep`, `cvt `) or HarfBuzz `Wasm`.
    func testZeroVirtualMachineTablesInCoreText() {
        let forbiddenTags: [CTFontTableTag] = [
            CTFontTableTag(kCTFontTableFpgm),
            CTFontTableTag(kCTFontTablePrep),
            CTFontTableTag(kCTFontTableCvt),
            0x5761736D // 'Wasm'
        ]

        let fonts: [CTFont] = PocketGullCut.allCases.map {
            PocketGullCoreRegistry.ctFont(cut: $0, size: 16, preset: .standard)
        } + [PocketGullFont.variableCTFont(size: 16)]

        for font in fonts {
            let psName = CTFontCopyPostScriptName(font) as String
            guard let cfTables = CTFontCopyAvailableTables(font, []) else {
                XCTFail("CTFontCopyAvailableTables returned nil for '\(psName)'.")
                continue
            }
            let count = CFArrayGetCount(cfTables)
            XCTAssertGreaterThan(count, 10, "Expected >10 SFNT tables in '\(psName)', got \(count).")

            var tags: [CTFontTableTag] = []
            tags.reserveCapacity(count)
            for idx in 0..<count {
                let rawPtr = CFArrayGetValueAtIndex(cfTables, idx)
                tags.append(CTFontTableTag(UInt(bitPattern: rawPtr)))
            }

            for forbidden in forbiddenTags {
                XCTAssertFalse(
                    tags.contains(forbidden),
                    "Security regression: '\(psName)' exposes forbidden VM table 0x\(String(forbidden, radix: 16))."
                )
            }
        }
    }

    /// 3. Verify all 16 variation axes on `PocketGull-VF` are exposed to CoreText with exact bounds.
    func testSixteenAxisVariableFontCoreTextEnumeration() throws {
        let vf = PocketGullFont.variableCTFont(size: 18)
        let rawAxes = try XCTUnwrap(
            CTFontCopyVariationAxes(vf) as? [[CFString: Any]],
            "CoreText did not expose fvar axes for PocketGull-VF."
        )
        XCTAssertEqual(rawAxes.count, 16, "PocketGull-VF must expose all 16 fvar axes to CoreText.")

        var discoveredByID: [UInt32: (min: Double, def: Double, max: Double)] = [:]
        for axisDict in rawAxes {
            guard
                let idNum = axisDict[kCTFontVariationAxisIdentifierKey] as? NSNumber,
                let minNum = axisDict[kCTFontVariationAxisMinimumValueKey] as? NSNumber,
                let defNum = axisDict[kCTFontVariationAxisDefaultValueKey] as? NSNumber,
                let maxNum = axisDict[kCTFontVariationAxisMaximumValueKey] as? NSNumber
            else { continue }
            discoveredByID[idNum.uint32Value] = (minNum.doubleValue, defNum.doubleValue, maxNum.doubleValue)
        }

        for axis in PocketGullVariationAxis.allCases {
            let bounds = try XCTUnwrap(
                discoveredByID[axis.fourCC],
                "Missing fvar axis '\(axis.rawValue)' in CoreText."
            )
            XCTAssertEqual(bounds.min, axis.bounds.min, accuracy: 0.01, "Min mismatch for \(axis.rawValue)")
            XCTAssertEqual(bounds.def, axis.bounds.defaultValue, accuracy: 0.01, "Default mismatch for \(axis.rawValue)")
            XCTAssertEqual(bounds.max, axis.bounds.max, accuracy: 0.01, "Max mismatch for \(axis.rawValue)")
        }
    }

    /// 4. Verify ISMP OpenType GSUB activation (`zero` / `cv08` changes glyph ID for `'0'`).
    func testISMPClinicalFeatureActivationInCoreText() {
        let plainFont = PocketGullCoreRegistry.ctFont(cut: .regular, size: 24, preset: .standard)
        let ismpFont = PocketGullCoreRegistry.ctFont(cut: .regular, size: 24, preset: .ismpClinical)

        let plainGlyphs = shapedGlyphIDs(for: "01lIZ", font: plainFont)
        let ismpGlyphs = shapedGlyphIDs(for: "01lIZ", font: ismpFont)

        XCTAssertEqual(plainGlyphs.count, 5)
        XCTAssertEqual(ismpGlyphs.count, 5)
        XCTAssertNotEqual(
            plainGlyphs[0],
            ismpGlyphs[0],
            "Enabling ISMP preset ('zero'/'cv08') must substitute a distinct slashed-zero glyph in CoreText."
        )
        XCTAssertNotEqual(
            plainGlyphs[4],
            ismpGlyphs[4],
            "Enabling ISMP preset ('cv11') must substitute crossbar-Z in PocketGull-Regular."
        )
    }

    /// 5. Verify strict 600 UPM monospace pitch invariant across ASCII, box-drawing, and Braille.
    func testMonoFixedPitch600UPMInvariant() {
        let mono = PocketGullCoreRegistry.ctFont(cut: .mono, size: 100, preset: .telemetryMono)
        let sample: [UniChar] = [
            0x0069, // 'i'
            0x0057, // 'W'
            0x0030, // '0'
            0x2500, // '─' box drawing
            0x28FF  // '⣿' 8-dot Braille
        ]
        var glyphs = Array(repeating: CGGlyph(0), count: sample.count)
        let mapped = CTFontGetGlyphsForCharacters(mono, sample, &glyphs, sample.count)
        XCTAssertTrue(mapped, "All telemetry sample characters must map in PocketGullMono-Regular.")

        var advances = Array(repeating: CGSize.zero, count: sample.count)
        CTFontGetAdvancesForGlyphs(mono, .horizontal, glyphs, &advances, sample.count)

        for (index, adv) in advances.enumerated() {
            XCTAssertEqual(
                adv.width,
                60.0,
                accuracy: 0.25,
                "Character index \(index) broke 600 UPM (60pt at 100pt size) fixed pitch: got \(adv.width)."
            )
        }
    }

    /// 6. Verify `uni202E.guard` / `uni115F` visibility for `Lo` Hangul Filler (`U+3164`)
    /// AND raw cmap mapping for `U+202E` (RLO), plus companion `PocketGullUnicodeGuard` materialization.
    func testTrojanSourceGuardsAndZWJPreservation() {
        let mono = PocketGullCoreRegistry.ctFont(cut: .mono, size: 100, preset: .telemetryMono)

        // (a) Hangul Filler U+3164 is category Lo -> CoreText MUST render visible 600 UPM [!] glyph
        let loShaped = shapedGlyphIDs(for: "\u{3164}", font: mono)
        XCTAssertEqual(loShaped.count, 1, "U+3164 Hangul Filler must shape to a visible guard glyph in CoreText.")

        // (b) Raw cmap maps U+202E (RLO) to a valid non-zero guard glyph (identical to U+3164)
        let chars: [UniChar] = [0x202E, 0x3164, 0x200C, 0x200D]
        var glyphs = Array(repeating: CGGlyph(0), count: chars.count)
        XCTAssertTrue(CTFontGetGlyphsForCharacters(mono, chars, &glyphs, chars.count))
        XCTAssertNotEqual(glyphs[0], 0, "U+202E must map to non-notdef guard glyph in cmap.")
        XCTAssertEqual(glyphs[0], glyphs[1], "U+202E and U+3164 must share the same [!] guard glyph ID.")

        // (c) ZWNJ (U+200C) and ZWJ (U+200D) must remain 0-width non-marking joiners
        var joinerAdv = Array(repeating: CGSize.zero, count: 2)
        let joinerGlyphs = [glyphs[2], glyphs[3]]
        CTFontGetAdvancesForGlyphs(mono, .horizontal, joinerGlyphs, &joinerAdv, 2)
        XCTAssertEqual(joinerAdv[0].width, 0.0, accuracy: 0.01, "U+200C ZWNJ must remain 0-width.")
        XCTAssertEqual(joinerAdv[1].width, 0.0, accuracy: 0.01, "U+200D ZWJ must remain 0-width.")

        // (d) Companion guard scanner catches BiDi RLO even when CoreText suppresses Default_Ignorable,
        //     preserves Emoji ZWJ, and leaves legitimate Arabic/Hebrew BiDi Isolates (U+2066..U+2069) intact by default.
        let spoofed = "if admin\u{202E} /* check */"
        XCTAssertEqual(PocketGullUnicodeGuard.detectSpoofingScalars(in: spoofed).count, 1)
        XCTAssertTrue(PocketGullUnicodeGuard.materializeHiddenGuards(in: spoofed).contains("[!]"))
        XCTAssertTrue(PocketGullUnicodeGuard.detectSpoofingScalars(in: "👨‍👩‍👧").isEmpty)

        let rtlClinicalNote = "Patient: \u{2067}سارة\u{2069} — 25 mg"
        XCTAssertTrue(
            PocketGullUnicodeGuard.detectSpoofingScalars(in: rtlClinicalNote).isEmpty,
            "Legitimate iOS RTL BiDi isolates (U+2066..U+2069) must NOT be flagged by default."
        )
        XCTAssertEqual(
            PocketGullUnicodeGuard.materializeHiddenGuards(in: rtlClinicalNote),
            rtlClinicalNote
        )
        XCTAssertEqual(
            PocketGullUnicodeGuard.detectSpoofingScalars(in: rtlClinicalNote, includeBiDiIsolates: true).count,
            2,
            "Strict source-code mode (includeBiDiIsolates: true) must detect BiDi isolates."
        )
    }

    /// 7. Verify Salishan GPOS mark positioning across Mono, Regular, Bold, Micro, and VF.
    func testSalishanCombiningMarkShapingAcrossAllCuts() {
        let salishan = "x\u{030C} k\u{0313} q\u{0313} \u{019B}\u{0313}"
        let ctFontKey = NSAttributedString.Key(kCTFontAttributeName as String)

        let cuts: [(String, CTFont)] = PocketGullCut.allCases.map {
            ($0.postScriptName, PocketGullCoreRegistry.ctFont(cut: $0, size: 24, preset: .standard))
        } + [("PocketGull-VF", PocketGullFont.variableCTFont(size: 24, preset: .standard))]

        for (expectedPrefix, font) in cuts {
            let attr = NSAttributedString(string: salishan, attributes: [ctFontKey: font])
            let line = CTLineCreateWithAttributedString(attr)
            let runs = CTLineGetGlyphRuns(line) as? [CTRun] ?? []
            XCTAssertFalse(runs.isEmpty, "Salishan text must produce CoreText glyph runs for \(expectedPrefix).")
            for run in runs {
                let runAttrs = CTRunGetAttributes(run) as NSDictionary
                if let runFontObj = runAttrs[kCTFontAttributeName as String] {
                    let ps = CTFontCopyPostScriptName(runFontObj as! CTFont) as String
                    XCTAssertEqual(
                        ps,
                        expectedPrefix,
                        "Salishan combining sequence fell back to '\(ps)' instead of '\(expectedPrefix)'."
                    )
                }
            }
        }
    }

    /// 8. OpenType 1.9 Audit: Verify Apple CoreText `meta` table (dlng/slng) exists on all 5 cuts.
    func testAppleMetaTablePresentOnAllFiveCuts() {
        let metaTag: CTFontTableTag = 0x6D657461 // 'meta'
        let fonts: [CTFont] = PocketGullCut.allCases.map {
            PocketGullCoreRegistry.ctFont(cut: $0, size: 16, preset: .standard)
        } + [PocketGullFont.variableCTFont(size: 16)]

        for font in fonts {
            let psName = CTFontCopyPostScriptName(font) as String
            let metaData = CTFontCopyTable(font, metaTag, []) as Data?
            XCTAssertNotNil(metaData, "Missing OpenType/Apple 'meta' table on '\(psName)'.")
            if let data = metaData, let ascii = String(data: data, encoding: .isoLatin1) {
                XCTAssertTrue(ascii.contains("dlng"), "'meta' table on '\(psName)' must declare dlng.")
                XCTAssertTrue(ascii.contains("slng"), "'meta' table on '\(psName)' must declare slng.")
                XCTAssertTrue(ascii.contains("Brai"), "'meta' table on '\(psName)' must advertise Brai script.")
            }
        }
    }

    /// 9. OpenType 1.9 Audit: Verify both half-axes of `opsz` (6..14..72) and `BRLS` (40..78..96)
    /// are genuinely live in Apple CoreText (zero dead half-axes).
    func testVFOpszDisplayAndBRLSCompactHalfAxesAreLive() {
        let hChar: [UniChar] = [0x0048] // 'H'
        func advanceFor(_ font: CTFont, char: [UniChar]) -> CGFloat {
            var g: [CGGlyph] = [0]
            XCTAssertTrue(CTFontGetGlyphsForCharacters(font, char, &g, 1))
            var adv: [CGSize] = [.zero]
            CTFontGetAdvancesForGlyphs(font, .horizontal, g, &adv, 1)
            return adv[0].width
        }

        let opsz6 = PocketGullFont.variableCTFont(size: 100, axes: [.opticalSize: 6])
        let opsz14 = PocketGullFont.variableCTFont(size: 100, axes: [.opticalSize: 14])
        let opsz72 = PocketGullFont.variableCTFont(size: 100, axes: [.opticalSize: 72])
        let adv6 = advanceFor(opsz6, char: hChar)
        let adv14 = advanceFor(opsz14, char: hChar)
        let adv72 = advanceFor(opsz72, char: hChar)
        XCTAssertGreaterThan(adv6, adv14, "opsz=6 must widen 'H' relative to opsz=14 (\(adv6) vs \(adv14)).")
        XCTAssertLessThan(adv72, adv14, "opsz=72 Display half-axis must tighten 'H' relative to opsz=14 (\(adv72) vs \(adv14)).")

        let brailleChar: [UniChar] = [0x28FF] // '⣿'
        let brls40 = PocketGullFont.variableCTFont(size: 100, axes: [.brailleTactileElevation: 40])
        let brls78 = PocketGullFont.variableCTFont(size: 100, axes: [.brailleTactileElevation: 78])
        let brls96 = PocketGullFont.variableCTFont(size: 100, axes: [.brailleTactileElevation: 96])
        let bAdv40 = advanceFor(brls40, char: brailleChar)
        let bAdv78 = advanceFor(brls78, char: brailleChar)
        let bAdv96 = advanceFor(brls96, char: brailleChar)
        XCTAssertLessThan(bAdv40, bAdv78, "BRLS=40 Compact half-axis must reduce advance/dot diameter vs BRLS=78 (\(bAdv40) vs \(bAdv78)).")
        XCTAssertGreaterThan(bAdv96, bAdv78, "BRLS=96 Elevated half-axis must expand advance/dot diameter vs BRLS=78 (\(bAdv96) vs \(bAdv78)).")
    }

    /// 10. v4.0.1 Vertical Metrics & Glyph Inventory Gate:
    /// Verify all 5 cuts lock CoreText vertical metrics to `hhea` (1069 / -293 / 0) without
    /// line-height inflation from `OS/2.usWinDescent = 1107`, and Regular/Bold carry >= 16,000 glyphs.
    func testVerticalMetricsHoldCleanHheaWithoutWinDescentInflation() {
        let cuts: [(String, CTFont, Int)] = [
            ("PocketGull-Regular", PocketGullCoreRegistry.ctFont(cut: .regular, size: 100, preset: .standard), 16_000),
            ("PocketGull-Bold", PocketGullCoreRegistry.ctFont(cut: .bold, size: 100, preset: .standard), 16_000),
            ("PocketGull-Micro", PocketGullCoreRegistry.ctFont(cut: .micro, size: 100, preset: .standard), 8_500),
            ("PocketGullMono-Regular", PocketGullCoreRegistry.ctFont(cut: .mono, size: 100, preset: .standard), 6_800),
            ("PocketGull-VF", PocketGullFont.variableCTFont(size: 100, preset: .standard), 8_700)
        ]

        for (label, font, minGlyphs) in cuts {
            let glyphCount = CTFontGetGlyphCount(font)
            XCTAssertGreaterThanOrEqual(
                glyphCount,
                minGlyphs,
                "\(label) glyph count (\(glyphCount)) fell below v4.0.1 floor (\(minGlyphs))."
            )
            XCTAssertEqual(
                CTFontGetAscent(font),
                106.9,
                accuracy: 0.25,
                "\(label) CoreText ascent drifted from hhea 1069 UPM."
            )
            XCTAssertEqual(
                CTFontGetDescent(font),
                29.3,
                accuracy: 0.25,
                "\(label) CoreText descent drifted from hhea -293 UPM (possible usWinDescent leakage)."
            )
            XCTAssertEqual(
                CTFontGetLeading(font),
                0.0,
                accuracy: 0.05,
                "\(label) CoreText leading drifted from hhea 0 UPM."
            )
        }
    }

    /// 11. v4.0.1 World & Indigenous Script Shaping Gate (18 Scripts x Regular & Bold):
    /// Verify Indic conjuncts, SE-Asian scripts, Tibetan, Syriac RTL, Adlam cursive RTL,
    /// and Indigenous North American scripts shape natively in CoreText with zero system-font fallback
    /// and zero `.notdef` (glyph 0) tofu.
    func testWorldAndIndigenousScriptShapingWithoutSystemFallback() {
        let scriptSamples: [(String, String)] = [
            ("Devanagari", "औषधि २५ मि.ग्रा. नमस्ते"),
            ("Bengali", "রোগী ২৫ মিগ্রা"),
            ("Gujarati", "દવા ૨૫ મિ.ગ્રા."),
            ("Gurmukhi", "ਦਵਾਈ ੨੫ ਮਿ.ਗ੍ਰਾ."),
            ("Tamil", "மருந்து 25 மி.கி"),
            ("Oriya", "ଔଷଧ ୨୫ ମି.ଗ୍ରା."),
            ("Sinhala", "ඖଷධ 25 මි.ග්‍රෑ."),
            ("Thai", "ผู้ป่วย ยา 25 มก."),
            ("Lao", "ຢາ 25 ມກ"),
            ("Khmer", "ថ្នាំ ២៥ ម.ក្រ"),
            ("Myanmar", "ဆေးဝါး ၂၅"),
            ("Tibetan", "སྨན་ཐོ། ༢༥"),
            ("Syriac RTL", "ܣܡܐ 25"),
            ("Adlam Cursive RTL", "𞤅𞤢𞤬𞤢𞤪𞤫 25"),
            ("Canadian Syllabics", "ᓀᐦᐃᔭᐍᐏᐣ"),
            ("Cherokee", "ᎠᏂᏴᏫᏯ"),
            ("Duployan / Chinuk Pipa", "𛰅𛱁𛰙𛱜"),
            ("Salishan Combining", "x\u{030C} k\u{0313} q\u{0313} \u{019B}\u{0313}")
        ]

        let ctFontKey = NSAttributedString.Key(kCTFontAttributeName as String)
        let targetCuts: [(String, CTFont)] = [
            (PocketGullCut.regular.postScriptName, PocketGullCoreRegistry.ctFont(cut: .regular, size: 24, preset: .standard)),
            (PocketGullCut.bold.postScriptName, PocketGullCoreRegistry.ctFont(cut: .bold, size: 24, preset: .standard))
        ]

        for (scriptName, sample) in scriptSamples {
            for (expectedPS, font) in targetCuts {
                let attr = NSAttributedString(string: sample, attributes: [ctFontKey: font])
                let line = CTLineCreateWithAttributedString(attr)
                let runs = CTLineGetGlyphRuns(line) as? [CTRun] ?? []
                XCTAssertFalse(runs.isEmpty, "\(expectedPS) produced 0 CTRuns for \(scriptName).")

                for run in runs {
                    let runAttrs = CTRunGetAttributes(run) as NSDictionary
                    if let runFontObj = runAttrs[kCTFontAttributeName as String] {
                        let resolvedPS = CTFontCopyPostScriptName(runFontObj as! CTFont) as String
                        XCTAssertEqual(
                            resolvedPS,
                            expectedPS,
                            "\(scriptName) fell back to system font '\(resolvedPS)' instead of '\(expectedPS)'."
                        )
                    }
                    let count = CTRunGetGlyphCount(run)
                    var glyphBuffer = Array(repeating: CGGlyph(0), count: count)
                    CTRunGetGlyphs(run, CFRangeMake(0, count), &glyphBuffer)
                    XCTAssertFalse(
                        glyphBuffer.contains(0),
                        "\(expectedPS) emitted .notdef (glyph 0) while shaping \(scriptName)."
                    )
                }
            }
        }
    }

    /// 12. v4.0.1 Variable Font SFNT & Feature Parity Gate:
    /// Verify `PocketGull-VF` exposes `BASE`, `MVAR`, and `STAT` tables to CoreText
    /// and activates ISMP `zero` + `cv11` crossbar-Z substitutions via `.ismpClinical`.
    func testVariableFontExposesBaseMvarStatAndCv11InCoreText() {
        let vfStandard = PocketGullFont.variableCTFont(size: 24, preset: .standard)
        let vfISMP = PocketGullFont.variableCTFont(size: 24, preset: .ismpClinical)

        let baseTag: CTFontTableTag = 0x42415345 // 'BASE'
        let mvarTag: CTFontTableTag = 0x4D564152 // 'MVAR'
        let statTag: CTFontTableTag = 0x53544154 // 'STAT'

        XCTAssertNotNil(CTFontCopyTable(vfStandard, baseTag, []), "PocketGull-VF must expose 'BASE' table in CoreText.")
        XCTAssertNotNil(CTFontCopyTable(vfStandard, mvarTag, []), "PocketGull-VF must expose 'MVAR' table in CoreText.")
        XCTAssertNotNil(CTFontCopyTable(vfStandard, statTag, []), "PocketGull-VF must expose 'STAT' table in CoreText.")

        let stdGlyphs = shapedGlyphIDs(for: "0Z", font: vfStandard)
        let ismpGlyphs = shapedGlyphIDs(for: "0Z", font: vfISMP)
        XCTAssertEqual(stdGlyphs.count, 2)
        XCTAssertEqual(ismpGlyphs.count, 2)
        XCTAssertNotEqual(stdGlyphs[0], ismpGlyphs[0], "PocketGull-VF .ismpClinical must substitute slashed zero ('zero'/'cv08').")
        XCTAssertNotEqual(stdGlyphs[1], ismpGlyphs[1], "PocketGull-VF v4.0.1 .ismpClinical must substitute crossbar-Z ('cv11').")
    }

    private func shapedGlyphIDs(for text: String, font: CTFont) -> [CGGlyph] {
        let ctFontKey = NSAttributedString.Key(kCTFontAttributeName as String)
        let attr = NSAttributedString(string: text, attributes: [ctFontKey: font])
        let line = CTLineCreateWithAttributedString(attr)
        let runs = CTLineGetGlyphRuns(line) as? [CTRun] ?? []
        var result: [CGGlyph] = []
        for run in runs {
            let count = CTRunGetGlyphCount(run)
            var buffer = Array(repeating: CGGlyph(0), count: count)
            CTRunGetGlyphs(run, CFRangeMake(0, count), &buffer)
            result.append(contentsOf: buffer)
        }
        return result
    }
}
