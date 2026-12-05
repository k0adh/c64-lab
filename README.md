# C64 Lab

C64 Lab is a workspace for writing original Commodore 64 programs and testing them in the VICE emulator. The goal is a repeatable workflow that takes source code from a clean checkout to a working `.prg` file that can also be tested on a Commodore 64 Ultimate when hardware is available.

## First milestone

1. Build a tiny Commodore BASIC program into a `.prg` file and record the build and run steps.
2. Load and run it in VICE, then verify that the emulated screen displays `HELLO VICE`.
3. Repeat the build and emulator check from a clean checkout.

A small repair game is a candidate for the first playable build. It would have tile movement, walls, a win condition, and a restart. That gives the VICE monitor a practical test. Send input and verify that the player can enter an open tile and is blocked by a wall.

## Later experiments

- Try C and 6510 assembly alongside BASIC.
- Explore an MCP connection that lets a coding assistant load programs, send input, and inspect VICE. Try remote access on Linux once the local workflow is repeatable.
- Explore GEOS and a text-mode browser.
