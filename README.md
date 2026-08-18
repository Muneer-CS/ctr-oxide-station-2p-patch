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

## Copyright and use

Copyright (c) 2026 Muneer Mahmoud. All rights reserved.

This project is proprietary. Viewing the source on GitHub does not grant permission to use, copy, modify, distribute, sublicense, sell, or otherwise exploit it. See the [proprietary copyright notice](LICENSE). Third-party materials remain subject to their respective owners' rights and license terms.
