# Local builder validation

Validation completed 2026-12-01 on the development PC.

- Clean supported GOG Balrum 1.7 JAR supplied by the user; input read only.
- Full source-only launcher completed, producing its own local VPK and prepared data. Existing local Maven cache, VitaSDK and matching prebuilt OpenAL prefix were used. The separate pinned OpenAL archive extraction, patch and source build also succeeded.
- All 4,220 entries in the rebuilt Java runtime archive matched the previous runtime by SHA-256.
- All 92 converted maps (2,580,212 tiles) matched previously verified decompressed map payloads.
- Native C replay: 3,108 of 3,109 translation units exactly matched the tested original port before the standalone and revised controls variants. The only remaining difference was duplicate stdio includes and whitespace. All seven standalone/control variant files matched. All 23 ARM groups rebuilt.
- The final local builder executable SHA-256: e335df8cfe19e40c3087c6cfaf30d647745bc207cf7565c2dd7a0ae7b895909e. Byte-identical to the freshly rebuilt production executable tested in isolated Vita3K, but not byte-identical to the previous hardware-tested Controls V2 executable.
- Production regenerated executable: external data preflight, original main-menu boot and continued rendering passed.
- Separate isolated diagnostic build: 20/20 Controls menu label assertions, Continue slot 20, right-stick movement, L+Select quickload restored map 0, tile 113,58, health 1170, mana 230. The diagnostic wrapper is not part of the distributed sources or production executable.
- Final locally produced VPK archive passed integrity, expected title ID D33B00017, version 01.00 and external-data-only file-list checks. The initial validated build used neutral LiveArea artwork; the updated package replaces it with the supplied custom artwork without recompiling the executable.
- No complete original game resource file or JAR entry found in the staged kit by size/CRC32 comparison. Generated game files, game binaries, PC JARs and save data are excluded. This is not a full copyright/provenance review of embedded code-matching patterns or derived metadata.

Outstanding: independently provisioned PC/dependency download path and newly generated VPK on physical hardware; rights and third-party license review. The previous quickload GC stall was not conclusively explained; the regenerated runtime passed this retest. This is a local builder release candidate, not a legal clearance or exhaustive gameplay test.

## Custom LiveArea artwork

The builder packages the supplied five-file LiveAreaDesigner artwork set unchanged, including its AD0 launch frame and boot picture. The artwork is provided by Digital33 Studios for this local staging task; its independent ownership and redistribution rights have not been verified. Review those rights before publishing.

## Eight-direction controller update

- The native sampler supports all eight stick directions, keeping the original 48/32 deadzone and adding angular hysteresis. Diagonals emit original dedicated keypad direction events (7, 9, 1, 3); cardinal directions retain the previous bindings. L shortcuts latch one cardinal direction until the stick returns to center.
- Host tests passed all eight direction sectors, 11 existing modifier chords, both release orders, deadzone, angular hysteresis, zoom, scrolling and modifier transitions.
- Isolated diagnostic run: all 20 menu labels passed; Continue slot 20 passed; original northeast and northwest key predicates passed. The original walker redirected a blocked northeast step; an unblocked northwest step passed (111,57 to 111,56). L+Select restored map 0, tile 113,58, HP 1170, MP 230. No game walking or collision code was changed.
- The private updated production VPK preserves all original VPK entries except eboot.bin, including the supplied LiveArea artwork and title ID. New executable SHA256: ed85cae5616c8c41ff44a4fae3bfed3e63ca7251f941fcde0839c57998830da0.
- The source-only builder's regenerated native bridge matches this update exactly; the four keypad key-edge additions match. Incremental compilation and diagnostic runtime passed; a new full end-to-end build and physical testing of this controller revision have not been performed. Previous validation above describes the preceding build.
