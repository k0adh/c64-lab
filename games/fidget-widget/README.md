# Fidget Widget

Five dials, fifteen boards, no clock. Point every arrow up. Green means aligned.
Press a number from **1 to 5** to rotate that arrow and both neighbours a
quarter turn clockwise. The ends touch, so 1 also turns 5 and 2.

**R** resets an unsolved board. At 99 moves use R to try again.
**Space** advances after a solve. After board 15 it starts a fresh run.
Solve in the displayed minimum to earn an ACE. Aim for 15 in one run.

Run from the repository root with `x64sc -autostart games/fidget-widget.prg`.
The program uses the standard uppercase C64 character set and KERNAL keyboard.
No joystick, keypad or sound required.

## Build and verify

From this directory with ACME and Python with py65 installed:

```sh
acme -l symbols fidget-widget.asm
python3 verify.py
cp fidget-widget.prg ..
```

The test injects keystrokes at GETIN in a 6502 emulator. It enumerates all
1,024 combinations of zero through three turns per key. Each gives a unique
starting board, and four turns of any key cancel out. That makes the sum of
the five turn counts the shortest solution. The test plays every board at
par, checks the score and wraparound, and tries an over-par solution.
