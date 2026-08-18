# CTR Oxide Station 2P Patch

A minimal, reproducible Python patcher for the NTSC-U release of **Crash Team
Racing** (SCUS-94426). It unlocks Oxide Station in the standard two-player race
selection, allowing two human players to race with six CPU opponents.

This repository contains source code and documentation only. It does not
include a game image, copyrighted assets, or a pre-patched image.

## Highlights

- Parses raw PlayStation Mode 2/2352 disc images and ISO9660 data
- Validates the exact clean source image before writing
- Creates a separate output and never edits the source
- Matches the complete structured Oxide Station record instead of guessing
- Regenerates Mode 2 Form 1 EDC, P parity, and Q parity
- Uses only the Python standard library
- Includes a read-only disc inspection utility and unit tests

## Verified result

The patch changes Oxide Station's unlock field from 0xFFFE ("one player only")
to 0xFFFF ("available by default"). ePSXe testing confirmed two human players,
six CPU racers, working AI navigation, lap/checkpoint tracking, and normal race
completion.

Only one raw CD sector differs from the verified source. One byte is game data;
the remaining changed bytes are regenerated EDC/ECC.

## Requirements

- Python 3.8 or newer
- A legally obtained, unmodified USA retail disc image
- Approximately 600 MB of free space

No third-party Python packages are required.

## Supported source

| Property | Required value |
|---|---|
| Region / serial | USA / SCUS-94426 |
| Format | Raw single-track MODE2/2352 BIN |
| Size / sectors | 605,698,800 bytes / 257,525 |
| MD5 | ab95bfca8a4bb3d90daa6519acf6e944 |

Every other revision is rejected. Do not bypass this validation.

## Usage

From the repository root:

    python src/ctr_oxide_station_patch.py "C:\path\to\original.bin" "C:\path\to\patched.bin"

Expected output:

    Patched raw offset 0x78A6D38, sector 53789
    Output bytes: 605698800
    Output MD5: 1fb5bebd2656426e8935d424a753c650

The original remains untouched. Load the new BIN through the emulator's normal
Run ISO workflow.

### Optional CUE

ePSXe can run the single-track BIN directly. Other emulators may prefer:

    FILE "patched.bin" BINARY
      TRACK 01 MODE2/2352
        INDEX 01 00:00:00

Keep the CUE and BIN together.

## Disc inspection

    python tools/inspect_psx_bin.py "C:\path\to\game.bin"

The utility validates raw sectors, reads the ISO9660 descriptor, calculates
MD5, and lists the filesystem without modifying the image.

## Tests

    python -m unittest discover -s tests -v

## Project structure

    docs/TECHNICAL_NOTES.md
    src/ctr_oxide_station_patch.py
    tests/test_sector_codes.py
    tools/inspect_psx_bin.py
    .gitattributes
    .gitignore
    LICENSE
    README.md
    SECURITY.md

## Limitations

- Supports only the verified USA retail image above.
- This is a mode-eligibility patch, not a graphics or widescreen mod.
- It does not add online functionality or make Nitros Oxide playable.
- Emulator graphics enhancements should be configured separately.
- Broader Multiplayer Maxed builds have different emulator and memory
  requirements and are not used here.

## Technical background

    Before: 0D 00 58 00 78 00 FE FF ED 01 00 00 DA 05 00 00
    After:  0D 00 58 00 78 00 FF FF ED 01 00 00 DA 05 00 00

The complete record is matched exactly once. Read
[Technical Notes](docs/TECHNICAL_NOTES.md) for the research trail, record
layout, sector correction, and validation details.

## Legal notice

Use this project only with a disc image you are legally entitled to modify.
Do not upload or distribute original or patched game images. Crash Team Racing,
PlayStation, and related names and assets belong to their respective owners.
This independent educational project is not affiliated with or endorsed by
Sony, Naughty Dog, or Activision.

## Acknowledgements

- [CTR-ModSDK](https://github.com/CTR-tools/CTR-ModSDK)
- [Redump disc metadata](https://redump.org/disc/2397/)
- [psx-spx CD-ROM documentation](https://psx-spx.consoledev.net/cdromfileformats/)

## Copyright and use

Copyright (c) 2026 Muneer Mahmoud. All rights reserved.

This project is proprietary. Viewing the source on GitHub does not grant permission to use, copy, modify, distribute, sublicense, sell, or otherwise exploit it. See the [proprietary copyright notice](LICENSE). Third-party materials remain subject to their respective owners' rights and license terms.
