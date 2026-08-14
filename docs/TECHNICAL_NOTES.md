# Technical Notes

## Goal

Expose Oxide Station in normal two-player racing without changing networking,
CPU AI, track geometry, or unrelated game data.

## Disc identity

- USA retail serial SCUS-94426
- Raw Mode 2/2352
- 605,698,800 bytes and 257,525 sectors
- MD5 ab95bfca8a4bb3d90daa6519acf6e944
- SHA-1 1bb785082def3fe25f6b46be06d4eaf33c5bc772

The ISO9660 primary volume descriptor at logical block 16 reports SCUS-94426.
The executable header reports load address 0x80010000.

## Relevant files

| File | Purpose |
|---|---|
| SCUS_944.26 | Main PS-X executable |
| BIGFILE.BIG | Main game-data archive |
| SOUNDS/KART.HWL | Game audio |
| XA/ | Streamed audio and music |
| SYSTEM.CNF | Boot configuration |

The menu table is in 230_Threads_MainMenu.bin inside BIGFILE.BIG, not the main
executable.

## Research evidence

CTR-ModSDK documents MainMenu_LevelRow and the relevant logic:

- include/ovr_230.h identifies 0xFFFE as Oxide Station's one-player value.
- decompile/General/230/D230.c contains the arcade-track table.
- 230_54_MM_TrackSelect_boolTrackOpen.c permits signed -2 only for one player.

## Menu record

The 16-byte NTSC-U structure contains level ID, video thumbnail, map texture,
unlock field, preview ID, and preview length.

    Before: 0D 00 58 00 78 00 FE FF ED 01 00 00 DA 05 00 00
    After:  0D 00 58 00 78 00 FF FF ED 01 00 00 DA 05 00 00

The complete record occurs exactly once:

- Raw offset 0x078A6D38
- Raw sector 53,789
- BIGFILE.BIG main-menu overlay 230

## Race data

Oxide Station is already a complete one-player race course. It contains AI
navigation, a starting grid, checkpoints, lap tracking, and finish logic.
Testing confirmed those systems with two humans and six CPUs.

## Sector correction

A Mode 2 Form 1 sector contains sync/addressing, duplicated XA subheader, 2,048
bytes of user data, EDC, P parity, and Q parity. After changing one user byte,
the patcher recalculates EDC and both parity layers for that sector.

The final image differs in exactly one sector and 37 bytes: one menu byte plus
36 resulting EDC/ECC bytes.

## Validation

- Output: 605,698,800 bytes / 257,525 sectors
- Output MD5: 1fb5bebd2656426e8935d424a753c650
- Different sectors: [53789]
- Differing bytes: 37

ePSXe testing confirmed startup, menu navigation, two human racers, six CPU
racers, AI navigation, lap/checkpoint tracking, and normal completion.

## Compatibility note

A community Multiplayer Maxed build was investigated but excluded. It performs
broader changes, targets DuckStation, and requires expanded memory and
emulator-specific settings. This repository contains the minimal patch
validated in ePSXe.

