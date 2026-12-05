# C64 Lab

C64 Lab is a workspace for writing original Commodore 64 programs and testing them in the VICE emulator. The goal is a repeatable workflow that takes source code from a clean checkout to a working `.prg` file that can also be tested on a Commodore 64 Ultimate when hardware is available.

## First milestone

1. Build a tiny Commodore BASIC program into a `.prg` file and record the build and run steps.
2. Load and run it in VICE, then verify that the emulated screen displays `HELLO VICE`.
3. Repeat the build and emulator check from a clean checkout.

A small repair game is a candidate for the first playable build. It would have tile movement, walls, a win condition, and a restart. That gives the VICE monitor a practical test. Send input and verify that the player can enter an open tile and is blocked by a wall.

## Second milestone

Run the verified `HELLO VICE` smoke test through a Model Context Protocol (MCP) tool on the Debian droplet.

1. Connect an MCP client to the tool over an authenticated connection.
2. Run `./smoke-test.sh` from the C64 Lab checkout and return the resulting PNG to the client.
3. Confirm that the screenshot returned through MCP shows `HELLO VICE` followed by `READY.`

If the smoke test fails, return the emulator log so the failure can be diagnosed from the client.

## Later experiments

- Try C and 6510 assembly alongside BASIC.
- Extend the MCP connection so a coding assistant can load programs, send input, and inspect VICE.
- Explore GEOS and a text-mode browser.
