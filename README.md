# BALRUM - PS Vita local builder

Digital33 Studios - unofficial port of Balcony Team's Balrum.

This source-only kit is a local build recipe, not a game download. It contains no original game JAR, original game resource files, precompiled Vita executable, VPK, generated game C source, or personal saves. It requires a compatible, legally obtained Balrum 1.7 installation. The validated input is the GOG JAR with SHA256 recorded in the builder. Other releases have not been verified.

## Prerequisites

- Windows with WSL (Ubuntu).
- Python 3, JDK 21, Apache Maven 3.9.x available on Windows PATH.
- VitaSDK at /usr/local/vitasdk in WSL, with vitaGL, vitaShark, SceShaccCgExt, libvorbis, libogg, libpng, zlib, mathneon, taiHEN and the Vita system import stubs installed. The validated compiler was arm-vita-eabi-gcc 15.2.0.
- WSL Python 3, CMake, patch, tar and the usual native build tools.
- Internet access for Maven and the pinned upstream dependency downloads, or supply the exact verified archives and a populated Maven cache. No game downloads are performed.
- Several GB of free PC disk space for local generated sources and build outputs. Use a new output folder with no spaces.

## Build and install

Run Build_Balrum_Vita.bat, enter the original PC installation directory and a new output folder, and allow the local build to complete. Or use:

```powershell
python Build_Balrum_Vita.py "C:\GOG Games\Balrum" "C:\BalrumVita"
```

The script validates the original JAR and all required resources, prepares the original assets and converts 92 maps, regenerates the save schema, patches the user-owned Java bytecode locally, compiles the native sources with TeaVM, applies the tested native runtime patches and controller layout, builds the native executable, and generates a VPK with the supplied custom LiveArea artwork.

If successful, the output contains:

- BALRUM.vpk - generated locally; install using VitaShell.
- Balrum/ - copy this folder to ux0:data/; the result must be ux0:data/Balrum/files/ and ux0:data/Balrum/data-ready-v1.
- work/ - private generated source, JARs and objects; do not upload or distribute.
- BUILD_COMPLETE.txt - success marker.

Vita requirements: homebrew-enabled Vita with VitaShell and libshacccg.suprx at ur0:data/libshacccg.suprx. Back up saves/config before installation. Existing prepared data can be reused if it matches this version. See CONTROLS.md for the revised layout.

## Optional dependency arguments

Run python Build_Balrum_Vita.py --help. The builder accepts a Maven cache, Maven executable, a directory of hash-verified upstream archives, or an existing matching OpenAL Vita installation. The preinstalled SDK and dependencies are not bundled. The clean, independently provisioned toolchain path still needs verification.

## Distribution status

Local builder candidate; no publication has occurred. Original game binaries and asset payloads are excluded. Patch scripts necessarily refer to original class/field names, selected generated-code matching patterns, and resource metadata; the rights review of those patches and port configuration/branding is not complete. The original Balrum EULA restricts extracting code and game content. The source-only architecture is not a legal clearance determination. Obtain any necessary permissions and complete license review before distribution. Third-party license inventory is incomplete. Do not distribute the generated VPK, prepared game data or intermediate build outputs.

The previous revised controls passed physical Vita testing. The complete source-only launcher has successfully generated a VPK and prepared data using the existing local SDK, Maven cache and OpenAL prefix. Its executable is byte-identical to the freshly compiled production executable that booted in Vita3K. A separate diagnostic build using the same regenerated runtime passed menu-label, Continue, movement and quickload checks. A fresh OpenAL source build also succeeded. Fresh-PC dependency installation and physical testing of the newly generated VPK remain unverified. See BUILD_VALIDATION.md.

## Custom LiveArea artwork

The builder packages the supplied five-file LiveAreaDesigner artwork set unchanged, including its AD0 launch frame and boot picture. The artwork is provided by Digital33 Studios for this local staging task; its independent ownership and redistribution rights have not been verified. Review those rights before publishing.

The latest controller revision adds eight-direction right-stick movement and retains single-direction L+right-stick shortcuts. Host tests and isolated emulator checks passed; the physical test of the diagonal update is pending. See CONTROLS.md and BUILD_VALIDATION.md.
