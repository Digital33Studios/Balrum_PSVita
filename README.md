# BALRUM - PS Vita V1.0

Unofficial PlayStation Vita port of Balcony Team's BALRUM, developed by **Digital33 Studios**.

Play BALRUM on your Vita with eight-direction analog movement, mouse-style cursor control, touchscreen support and dedicated controller shortcuts. Requires your own original PC game.

## Requirements

- Homebrew-enabled PS Vita with VitaShell.
- `libshacccg.suprx` installed at `ur0:data/libshacccg.suprx`.
- At least 600 MB free on the Vita.
- A clean, legally obtained BALRUM 1.7 PC installation (GOG version verified).
- Windows PC with Python 3 and Java 11 or newer available on PATH.

No VitaSDK, WSL, Maven or game compilation is required.

## Installation

1. Download and extract the standalone release.
2. Install `BALRUM.vpk` on your Vita using VitaShell.
3. On your PC, run `Prepare_Balrum_Data.bat` and enter the path to your original BALRUM installation (the folder containing `Balrum.jar` and `files`).
4. Copy the resulting `prepared/Balrum` folder to `ux0:data/` on your Vita.
5. Launch BALRUM from the LiveArea.

Your game data should be located as follows:

```text
ux0:data/Balrum/
    files/
    data-ready-v1
```

The converter uses your original files to prepare the game data and converts the maps locally. It does not modify your PC installation.

## Controls

See [CONTROLS.md](CONTROLS.md) for the full controller layout. Right analog stick moves the character in eight directions; left analog stick moves the cursor. Hold L first for controller shortcuts. L + Start quicksaves, L + Select quickloads.

## Updating and troubleshooting

Back up saves and configuration before updating. If you already have compatible prepared data, install the new VPK without converting the data again.

If preparation fails, check your original game version and Python/Java installation. The converter refuses mismatched resources or existing output folders. For a retry, rename the existing prepared output or select a new directory. If the game cannot find its data, check the folder structure above.

## Credits

- **Balcony Team** - Original game and content.
- **Digital33 Studios** - PS Vita port, optimizations, controls and data preparation tools.
- **Rinnegatamante** - vitaGL.
- **TeaVM, VitaSDK, OpenAL Soft and other open-source contributors** - Development tools and libraries.

## Disclaimer

Unofficial fan-made port; not affiliated with or endorsed by the original developers. The VPK includes compiled original game logic; original PC resource files are not included. Do not redistribute original or prepared game data.

See [COPYRIGHT.md](COPYRIGHT.md) and [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).
