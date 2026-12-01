# BALRUM — PS Vita Port

**Developed by Balcony Team**  
**PS Vita Port by Digital33 Studios**

## About

BALRUM is an isometric, turn-based, open-world RPG featuring exploration, survival, crafting, farming, building, and tactical combat.

This project brings the original Balrum experience to the PlayStation Vita through a native ARM port utilizing TeaVM and vitaGL, preserving the original game mechanics, graphics, audio, world maps, and content.

## Requirements

### PlayStation Vita

- A homebrew-enabled PS Vita or PS TV.
- VitaShell.
- `libshacccg.suprx` installed at `ur0:data/libshacccg.suprx`.
- Approximately 600 MB of available storage, with additional space recommended for save games.

### PC

- A legally obtained, compatible copy of Balrum 1.7.
- Python 3.
- Java 11 or newer.

The data preparation utility has been verified using the GOG release of Balrum 1.7. Other distributions have not been independently verified.

## Installation

### Step 1 — Install the VPK

Transfer `BALRUM.vpk` to your PS Vita using VitaShell via USB or FTP.

Navigate to the VPK and press Cross to install it.

Do not launch the game until the required game data has been prepared and transferred.

### Step 2 — Prepare the Game Data

Extract the contents of the standalone release archive to a folder on your PC.

The archive contains:

```text
BALRUM.vpk
Prepare_Balrum_Data.bat
Prepare_Balrum_Data.py
manifest.json
converter/
README.txt
CONTROLS.md
```

Run:

```text
Prepare_Balrum_Data.bat
```

When prompted, enter the full path to your original Balrum installation.

For example:

```text
C:\GOG Games\Balrum
```

The selected directory must contain `Balrum.jar` and the original `files` directory.

The preparation utility will automatically:

- Validate the original game resources.
- Copy the required game data.
- Convert all 92 original world maps into the Vita-compatible D33MAP format.
- Verify the converted map contents.
- Generate the required data completion marker.

Once completed, the utility will display a success message.

Your prepared game data will be located in:

```text
prepared\Balrum\
```

### Step 3 — Transfer the Game Data

Using VitaShell, transfer the prepared `Balrum` folder to:

```text
ux0:data/
```

Your final directory structure should resemble the following:

```text
ux0:
└── data/
    └── Balrum/
        ├── data-ready-v1
        └── files/
            ├── cache/
            ├── dialogs/
            ├── icons/
            ├── maps/
            ├── sounds/
            ├── textures/
            └── xml/
```

Additional directories and configuration files will be created automatically by the game.

**Important:** Ensure that you do not accidentally create a duplicate nested Balrum directory.

Correct:

```text
ux0:data/Balrum/files/
```

Incorrect:

```text
ux0:data/Balrum/Balrum/files/
```

### Step 4 — Launch the Game

Return to the PS Vita LiveArea and launch BALRUM.

The initial launch may take longer while the game initializes its resources and generates the necessary caches.

## Controls

### Standard Controls

| PS Vita | Action |
|---|---|
| Left Analog Stick | Move mouse cursor |
| Right Analog Stick | Character movement |
| Cross | Left mouse click |
| Circle | Right mouse click |
| Square | Middle mouse click |
| Triangle | Escape / Pause |
| Start | Confirm |
| L (Tap) | Next inventory tab |
| R (Tap) | Next action bar |
| D-Pad Up (Tap) | Zoom in |
| D-Pad Down (Tap) | Zoom out |
| D-Pad Up (Hold) | Scroll up |
| D-Pad Down (Hold) | Scroll down |
| Front Touchscreen | Direct interaction |
| Cross + Left Analog | Drag and drop |
| L + R | On-screen keyboard when entering text |

### Shortcut Controls

Hold L while pressing the corresponding input.

| Combination | Action |
|---|---|
| L + D-Pad Up | Character |
| L + D-Pad Down | Inventory |
| L + D-Pad Left | Spellbook |
| L + D-Pad Right | Journal |
| L + Right Analog Up | Map |
| L + Right Analog Down | Building |
| L + Right Analog Left | Combine |
| L + Right Analog Right | Known recipes |
| L + Cross | Take all |
| L + Start | Quicksave |
| L + Select | Load quicksave |

The in-game **Options > Controls** menu displays the corresponding PS Vita bindings for supported keyboard actions.

## D33MAP Conversion

The original PC release of Balrum stores its world maps as GZIP-compressed, serialized Java objects using the `.obc` file extension.

To support native map loading on the PS Vita, Digital33 Studios developed a custom binary map format known as **D33MAP**.

The preparation utility converts the original map files:

```text
example.obc
```

Into:

```text
example.obc.d33map
```

The converted format preserves the original map dimensions, terrain, decorations, objects, NPC identifiers, container locations, and container item identifiers.

All 92 original maps, containing approximately 2.58 million tiles, are converted and validated during the preparation process.

Textures, audio, dialogue, and other required original game resources are copied without modification.

## Updating the Game

If you already have the standalone edition installed, you do not need to prepare or transfer the original game data again unless an update specifically requires it.

Install the updated VPK over your existing installation.

Your save games are stored separately from the application at:

```text
ux0:data/Balrum/files/saves/
```

Your game configuration is stored at:

```text
ux0:data/Balrum/config_new.xml
```

Backing up your save games and configuration before installing updates is recommended.

## Troubleshooting

### Missing Game Data

Verify that the following directory and marker file exist:

```text
ux0:data/Balrum/files/
ux0:data/Balrum/data-ready-v1
```

Make sure the entire prepared folder has been transferred.

### Python or Java Not Recognized

Ensure Python 3 and Java 11 or newer are installed and available through your system PATH.

You can verify their installation by opening Command Prompt and running:

```bash
python --version
java -version
```

### Resource Validation Failed

The preparation utility validates resources against a known compatible Balrum 1.7 installation.

Modified game resources, incomplete installations, or incompatible game versions may fail validation.

Use a clean, compatible installation of the original game.

### Game Fails to Launch

Verify that `libshacccg.suprx` is installed correctly and that all required game data has been transferred.

### Reporting Issues

When reporting an issue, please include a description of the problem, your game version, and any available logs from:

```text
ux0:data/Balrum_Performance.log
ux0:data/Balrum_Loading.log
ux0:data/Balrum_Game_Runtime.log
ux0:data/Balrum_Fatal_CallSites.log
```

## Credits

- **Balcony Team** — Original game development, artwork, music, and content.
- **Digital33 Studios** — PS Vita port, native runtime adaptation, optimization, controller integration, and D33MAP conversion.
- **Rinnegatamante** — vitaGL.
- **VitaSDK Contributors** — PS Vita homebrew development toolchain.
- **TeaVM Contributors** — Java ahead-of-time compilation technology.

## Disclaimer

This is an unofficial PS Vita port of Balrum.

The standalone release does not include the original PC game resource files. Users are required to obtain their own legally purchased copy of Balrum.

All original game content and intellectual property remain the property of their respective copyright holders.

This project is not affiliated with or endorsed by Balcony Team.

Redistribution remains subject to the applicable rights and licenses of the original game and included software components.

This read-me was generated using AI *It really helps get everything out and gets the point across!*

---

**Digital33 Studios**  
*Bringing games to the PlayStation Vita.*
