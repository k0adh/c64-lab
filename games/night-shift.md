# Night Shift · A Raccoon at Large

![A night on the town](night-shift.gif)

[Download the C64 program](night-shift.prg) and run `x64sc -autostart night-shift.prg` or load the PRG and type RUN. Press Space or fire to begin.

Bring 3, 4 and then 5 snacks back to the DEN on three successive nights. Each night gives you 90 turns. Take your time thinking. The clock advances only when you move or wait.

| Action | Keys |
|---|---|
| Walk left / right | 4 / 6 or A / D |
| Ladder up / down | 8 / 2 or W / S |
| Vault three spaces left / right | 7 / 9 |
| Vault in the direction you face | Space |
| Wait one turn | 5 or period |
| Toggle sound / quit to BASIC | M / Q |

Joystick port 2 also works. Release between moves and press fire to vault. The number row works if your emulator reserves the keypad.

Land on a green bin to raid it. The bins move between nights. Cats patrol the roofs and streets, moving one step per turn. Walking into a cat blocks your step, even when you would swap places. Vault over it or wait. A blocked step or sharing a landing spot costs four extra turns and prevents pickup. Try waiting a turn. The middle walkway is safe. At 20 turns remaining the garbage crew takes the middle district's street bin. Look for a hidden snack on the far roof. A perfect run banks 21.

The soundtrack leaves room for silence. Listen for passing traffic and drain drips, a rustle when you vault, a rattling lid when you raid a bin and a cat call when caught. M silences all three SID voices without costing a turn.

## Build and test

Run `acme night-shift.asm` to build from the self-contained source, including the character set, sprites, maps and SID effects. The preview reconstructs video memory at turn boundaries during a scripted 6502 run. It omits intermediate animation and uses illustrative timing. CPU tests used simulated keyboard, joystick and raster input. Hardware and audio still need a playtest.
