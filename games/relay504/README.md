# RELAY / 504

Original stock-Commodore 64 cartridge exploration game.

You are surveying 63 remote sectors, each containing 8 relay vaults. Recover three
yellow relays and reach the green exit. Try to match PAR (the ideal route length).
Each vault is different. No time penalty or lives; the challenge is route planning.

## Run

The CRT is Ocean type 1, 512 KiB (64 x 8 KiB), hardware ID 5.
Build the actual cartridge from the reproducible Python generator:
```sh
python3 build_relay504.py --output relay504.crt
x64sc -cartcrt relay504.crt
```
On a headless Linux host:
```sh
xvfb-run -a x64sc -cartcrt relay504.crt -warp -limitcycles 3000000 -exitscreenshot relay504-boot.png
```
Use a local VICE window (or C64 Ultimate cartridge mount) for interaction.
The existing C64 Lab MCP keyboard tool does not accept a cartridge filename.

* Menu: A/D or joystick 2 left/right selects a sector; Space/fire enters.
* Game: WASD or joystick 2 moves. R resets the current vault; Q opens the menu.
* Collect all three relays, then reach the exit. Each cleared vault advances
  automatically. Sector 63 vault 8 displays the final transmission message.
* Sector selection is a coarse resume mechanism; there is no persistent save.

## Hardware

A 512 KiB Ocean ROM supplies each 8 KiB bank at $8000-$9FFF; bank
switching writes $80 | bank to $DE00. The cold boot copies 4 KiB to $C000
before switching banks. All gameplay executes on a 6510 at original C64 clock.
The other 63 banks each hold eight complete 1024-byte vault records.
A 1 KiB map is loaded from ROM per vault. No REU, accelerator, disk image,
host callback, or extra hardware except the cartridge.

RAM: $0400 screen, $2000 character set, $3000 map + metadata, $C000 engine,
zero-page $02-$19 game variables, original hardware stack. Uses CIA matrix
and joystick input, raster pacing and SID tones. On a cold start, the 6510
port output latch must be written before setting its DDR to avoid bank-out.

To independently rebuild the engine:
```sh
acme -f plain -o boot.bin -l labels.txt relay504.asm
python3 build_relay504.py --assemble acme --output relay504.crt
```

## Validation

- VICE 3.9 x64sc, stock machine model (PAL MOS8565): real cartridge cold
  boot, title, sector 1 load, menu A selects sector 63, Space loads its map,
  D moves the player and increments moves. Actual screenshots taken.
- VICE cartconv detects Ocean hardware ID 5, 8K mode and 64 CHIP records.
- Instruction-level test via py65 (reduced bus model, not full VICE):
  solved all eight vaults in sector 1, crossed the 1->2 bank boundary,
  solved the final vault starting from a test fixture, and checked every
  room's ROM copy and render against its source data.
- All 504 maps are generated deterministically, unique, and connected.
- Physical hardware, joystick, sound output and NTSC have not been tested.
  Full campaign playthrough has not been performed.

Run the instruction-level test with py65 installed:
```sh
python3 build_relay504.py --output relay504.crt
python3 test_relay504.py
```
