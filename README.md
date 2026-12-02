# BALRUM — PS Vita V1.0

An unofficial PlayStation Vita port of Balcony Team's BALRUM, developed by **Digital33 Studios**.

This port requires a legally obtained copy of BALRUM 1.7. Original game files and compiled game executables are not included.

## Features

- Native PS Vita gameplay.
- Optimized rendering and performance.
- Eight-direction movement using the right analog stick.
- Left analog stick cursor control and touchscreen support.
- Dedicated controller shortcuts.
- Original gameplay, graphics, music and sound effects.
- Save, load, quicksave and quickload support.
- Custom PS Vita LiveArea artwork.

## Requirements

### PC

- BALRUM 1.7 (GOG version verified).
- Windows with WSL (Ubuntu).
- Python 3.
- Java JDK 21.
- Apache Maven 3.9.x.
- VitaSDK installed at `/usr/local/vitasdk` within WSL.
- Required VitaSDK libraries: vitaGL, vitaShark, SceShaccCgExt, libvorbis, libogg, libpng, zlib, mathneon, taiHEN and Vita system import stubs.
- Python 3, CMake, patch, tar and native build tools within WSL.
- Internet connection for development dependencies.
- Several gigabytes of available disk space.

### PS Vita

- Homebrew-enabled PlayStation Vita.
- VitaShell.
- `libshacccg.suprx` installed at `ur0:data/libshacccg.suprx`.
- At least 600 MB of available storage.

## Installation

### 1. Build the game

Download and extract the latest release.

Run `Build_Balrum_Vita.bat` and enter:

- The directory containing your original BALRUM installation.
- A new output directory without spaces in its path.

Alternatively, run the following command:

```powershell
python Build_Balrum_Vita.py "C:\GOG Games\Balrum" "C:\BalrumVita"
```

The builder prepares the required game data, converts the maps into a Vita-compatible format and generates the VPK.

### 2. Install the VPK

Once the build completes, transfer the generated `BALRUM.vpk` to your Vita and install it using VitaShell.

### 3. Transfer the game data

Copy the generated `Balrum` folder to `ux0:data/`.

Your directory structure should look like this:

```
ux0:data/
└── Balrum/
    ├── files/
    └── data-ready-v1
```

Launch BALRUM from the LiveArea.

## Controls

| Action | PS Vita Control |
|---|---|
| Movement | Right analog stick (8 directions) |
| Mouse cursor | Left analog stick |
| Left click | Cross |
| Right click | Circle |
| Middle click | Square |
| Escape / Pause | Triangle |
| Confirm | Start |
| Inventory | L + D-pad Down |
| Journal | L + D-pad Right |
| Spellbook | L + D-pad Left |
| Character | L + D-pad Up |
| Building | L + Right Stick Down |
| Map | L + Right Stick Up |
| Known Recipes | L + Right Stick Right |
| Combine | L + Right Stick Left |
| Quicksave | L + Start |
| Quickload | L + Select |
| Take All | L + Cross |
| Zoom In | D-pad Up (tap) |
| Zoom Out | D-pad Down (tap) |
| Scroll | D-pad Up / Down (hold) |
| Next Inventory Tab | L (tap) |
| Next Action Bar | R (tap) |
| Drag and Drop | Cross + Left Stick |
| Direct Interaction | Front Touchscreen |
| Text Entry | L + R |

## Updating

Back up your saves and configuration before installing an update.

Existing compatible game data does not need to be converted again unless otherwise specified.

## Troubleshooting

- Ensure you are using the supported BALRUM 1.7 installation.
- Verify that all required development dependencies are installed.
- Ensure the output directory does not already exist or contain spaces.
- Check that the prepared game data is located at `ux0:data/Balrum/`.
- Confirm that `libshacccg.suprx` is installed correctly.

For additional build options, run:

```powershell
python Build_Balrum_Vita.py --help
```

## Credits

- **Balcony Team** — Original game, artwork, music and game design.
- **Digital33 Studios** — PS Vita port, platform adaptations, performance optimizations, controls and conversion utilities.
- **Rinnegatamante** — vitaGL.
- **TeaVM, VitaSDK and OpenAL Soft contributors** — Development tools and libraries.

## Disclaimer

This is an unofficial fan-made port and is not affiliated with or endorsed by the original developers.

All original BALRUM content remains the property of its respective copyright holders. Users must supply their own legally obtained copy of the game.

Do not redistribute generated VPKs, original game data or intermediate game build files.

See `COPYRIGHT.md` and `THIRD_PARTY_LICENSES.md` for additional information.
