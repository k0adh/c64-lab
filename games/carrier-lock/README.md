# Carrier Lock

A late-night signal out of Lethbridge. Three bands, fifteen letters, three lives. A one-button timing game for the Commodore 64 from Carbon & Silicon Software.

![Two sweeps of the tuning dial](carrier-lock.gif)

Run `x64sc -autostart carrier-lock.prg` at normal speed. Press Space to begin and release it. Tap Space each time the white pointers line up with the green zone. A hit decodes one letter. A bad tap or an entire missed sweep costs a life. The direction reverses after every attempt. The target shrinks after every five letters. Press Space after the result to play again.

The 300-baud broadcast is fictional. The game runs offline with no modem. Timing follows the display refresh, so NTSC plays faster than PAL.

## Timing feedback

EARLY and LATE measure the last tap in display frames relative to the midpoint of the green window in the direction of travel. DEAD CENTRE means the midpoint sample (the later middle frame for even windows). One frame is about 20 ms on PAL or 17 ms on NTSC. You can land early or late and still score. NO SIGNAL means the sweep ended without a tap.

HITS counts successes over all attempts, including timeouts. BEST shows the longest unbroken hit streak this run. NEAR counts taps exactly one dial cell outside either edge. These counters reset on replay. The three target windows remain 20, 9 and 6 frames wide.

## Build and test

Run these commands in this directory with ACME and Python 3 in a virtual environment.

```sh
acme -l symbols carrier-lock.asm
python3 -m pip install py65
python3 test.py
```

The test drives the PRG with simulated raster and Space key input. It verifies all letters, holding Space, missed sweeps, early taps and replay. The preview renders screen and colour RAM. Live VICE timing, SID audio and original hardware still need playtesting.
