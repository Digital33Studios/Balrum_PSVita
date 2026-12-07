<img width="1032" height="581" alt="20261128_161505" src="https://github.com/user-attachments/assets/df6c02c8-619b-4c32-bc9f-b846549bcb72" />
# BALRUM — PS Vita V1.0

An unofficial PlayStation Vita port of **BALRUM**, originally developed by Balcony Team, brought to the PS Vita by **Digital33 Studios**.

BALRUM is an open-world, turn-based RPG featuring exploration, crafting, farming, construction, survival, combat and character progression.

## Features

- Native PS Vita port.
- Hardware-accelerated rendering using vitaGL.
- Optimized performance and memory management.
- Eight-direction analog movement.
- Analog cursor control and touchscreen support.
- Dedicated PS Vita controller shortcuts.
- Save, load, quicksave and quickload support.
- Custom LiveArea artwork.
- Tested on physical PS Vita hardware.

## Requirements

**PlayStation Vita**

- Homebrew-enabled PS Vita or PS TV.
- VitaShell.
- `libshacccg.suprx` installed at `ur0:data/libshacccg.suprx`.
- At least 600 MB of free storage.

**PC**

- A legally obtained copy of BALRUM 1.7 (GOG version verified).
- Python 3.
- Java 11 or newer.

No SDK, compiler or development environment is required.

## Installation

1. Download and extract `BALRUM_V1.0_Standalone.zip` from the Releases section.
2. Install `BALRUM.vpk` on your Vita using VitaShell.
3. On your PC, run `Prepare_Balrum_Data.bat`.
4. Enter the path to your original BALRUM installation.
5. Once preparation is complete, copy the `Balrum` folder from the `prepared` directory to `ux0:data/` on your Vita.
6. Launch BALRUM from the LiveArea and enjoy!

### Required folder structure

```
ux0:data/
└── Balrum/
    ├── files/
    └── data-ready-v1
```

The data preparation utility converts the required game resources without modifying your original PC installation.

## Controls

| Action | PS Vita |
|---|---|
| Character Movement | Right Analog Stick (8 directions) |
| Mouse Cursor | Left Analog Stick |
| Left Mouse Button | Cross |
| Right Mouse Button | Circle |
| Middle Mouse Button | Square |
| Escape / Pause | Triangle |
| Confirm | Start |
| Inventory | L + D-Pad Down |
| Journal | L + D-Pad Right |
| Spellbook | L + D-Pad Left |
| Character | L + D-Pad Up |
| Building | L + Right Stick Down |
| Map | L + Right Stick Up |
| Known Recipes | L + Right Stick Right |
| Combine | L + Right Stick Left |
| Quicksave | L + Start |
| Quickload | L + Select |
| Take All | L + Cross |
| Zoom In | D-Pad Up (Tap) |
| Zoom Out | D-Pad Down (Tap) |
| Scroll Up | D-Pad Up (Hold) |
| Scroll Down | D-Pad Down (Hold) |
| Next Inventory Tab | L (Tap) |
| Next Action Bar | R (Tap) |
| Drag and Drop | Cross + Left Analog Stick |
| Touch Interaction | Front Touchscreen |
| Text Entry | L + R (Active Text Field) |

Hold L before activating a shortcut. Use the original default keyboard bindings for proper controller functionality.

## Updating

When updating from a previous compatible version, simply install the new VPK over the existing installation.

Back up your saved games and configuration files before updating.

## Troubleshooting

- Ensure your original PC installation is BALRUM 1.7.
- Verify that Python and Java are installed and available on your PC.
- Ensure the prepared game data is located at `ux0:data/Balrum/`.
- Verify that `libshacccg.suprx` is installed correctly.
- If data preparation fails, use a clean copy of the original game and a new output directory.

Report bugs through the GitHub Issues section. Include your Vita model, firmware version, a description of the issue and any available logs.

## Credits

- **Balcony Team** — Original game, design, graphics, music and sound.
- **Digital33 Studios** — PS Vita port, platform adaptations, performance optimizations, controller implementation and data preparation tools.
- **Rinnegatamante** — vitaGL.
- **VitaSDK contributors** — PS Vita development tools and libraries.
- **TeaVM contributors** — Ahead-of-time Java compilation.
- **OpenAL Soft contributors** — Audio library.
- **PS Vita Homebrew Community** — Continued support for the platform.

## Disclaimer

This is an unofficial fan-made port and is not affiliated with or endorsed by Balcony Team.

An original copy of BALRUM is required. The standalone VPK incorporates compiled original game logic but does not include the original PC resource files.

All original game content remains the property of its respective copyright holders. Do not redistribute original or converted game data.

AI was used in the generation of this readme *Hell, who really wants to type all this shit out anyways*

See [COPYRIGHT.md](COPYRIGHT.md) and [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) for additional information.

---

**Digital33 Studios © 2026**

Keeping the PS Vita alive.
