# One Breath

A 6510 arcade game for a stock Commodore 64. Bank 30 pearls in five dives.
The safest shell pays just one. The wreck pays five.

![CPU playthrough](one-breath.gif)

Autostart the PRG on a fresh C64 in VICE at normal speed.

    x64sc -autostart one-breath.prg

- Tap 8 / 4 / 6 / 2 for up / left / right / down. WASD, C64 cursor codes and joystick port 2 also work. VICE can map the keypad to a joystick. Use the number row if keypad events don't reach the C64.
- Press down, space or fire to dive. Tap a direction for each step. Release the stick between moves.
- Swim onto shells. The number at the left is their pearl value. Jellyfish patrol horizontally and wrap at the edges. Contact or empty air costs the dive and everything in your bag.
- Reach the surface anywhere to bank. Each new dive refreshes the shells and refills your air. The bank survives a failed dive.
- Space or fire replays after victory or defeat. Q returns to BASIC. Best score lasts until you quit.

Build in this directory with ACME using `acme one-breath.asm`. The custom character set is embedded. No external assets or expansion required.

Tested using a 6502 CPU harness with simulated input and raster timing. The preview renders actual screen and colour RAM with illustrative timing. Sound and VICE hardware integration remain unverified.
