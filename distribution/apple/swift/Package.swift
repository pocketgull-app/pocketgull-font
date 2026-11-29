// swift-tools-version: 5.9
// SPDX-License-Identifier: Apache-2.0
// PocketGull Font Superfamily v4.0.0 — Apple Swift Package Manager Manifest
// Fonts licensed under SIL Open Font License 1.1 (Zero Reserved Font Names).

import PackageDescription

let package = Package(
    name: "PocketGullFont",
    platforms: [
        .iOS(.v15),
        .macOS(.v12),
        .watchOS(.v8),
        .tvOS(.v15),
        .visionOS(.v1)
    ],
    products: [
        /// Complete 5-cut Apple package: Regular, Bold, Micro, Mono, and 16-axis Variable Font (VF).
        .library(
            name: "PocketGullFont",
            targets: ["PocketGullFont"]
        ),
        /// Lean 4-cut static package (~8.5 MB, excludes 17.4 MB VF) tuned for watchOS & WidgetKit memory budgets.
        .library(
            name: "PocketGullClinicalCore",
            targets: ["PocketGullClinicalCore"]
        )
    ],
    dependencies: [],
    targets: [
        .target(
            name: "PocketGullClinicalCore",
            dependencies: [],
            path: "Sources/PocketGullClinicalCore",
            resources: [
                .process("Resources")
            ]
        ),
        .target(
            name: "PocketGullFont",
            dependencies: ["PocketGullClinicalCore"],
            path: "Sources/PocketGullFont",
            resources: [
                .process("Resources")
            ]
        ),
        .testTarget(
            name: "PocketGullFontTests",
            dependencies: ["PocketGullFont"],
            path: "Tests/PocketGullFontTests"
        )
    ]
)
