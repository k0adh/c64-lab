# TAPE/64 • SPY

A stock ticker for a C64. The program runs offline with three saved SPY sessions in memory. Each entry on the paper tape represents a completed five-minute bar. The files contain no individual trade prints or volume. No account, network or expansion RAM is used.

[Cartridge](SPY-Tape64.crt?raw=true) · [Program](SPY-Tape64.prg?raw=true) · [Source archive with CSVs](SPY-Tape64-source.zip?raw=true)

![Ten seconds of the SPY tape and candlestick chart running in VICE](SPY-Tape64.gif)

## Start in VICE

The fastest route is the Magic Desk cartridge. Run either command from this directory or the folder containing the download.

```sh
x64sc -cartcrt SPY-Tape64.crt
```

Or inject the standard C64 program directly into memory.

```sh
x64sc -autostartprgmode 1 -autostart SPY-Tape64.prg
```

Use one format at a time. The PRG has a BASIC startup line that runs SYS 2061. If loaded manually at $0801, type RUN. To leave the program, close the emulator or detach the cartridge and reset.

## First run

The replay starts at 12:10 p.m. New York time on Dec 8, 2026 with 32 complete bars on screen. Press R for the first close at 9:35 a.m. The dates cycle through Dec 8, Dec 7 and Jul 28, 2026, then repeat. There are 78 bars per day. The time at the bottom right of the chart is the current bar's closing time.

| Key | Action |
| --- | --- |
| Space | Pause or resume |
| N | Advance one bar and pause |
| R | Rewind the current day |
| D | Go to the first bar of the next day |
| S | Change tape speed between 1, 2 and 4 pixels per video frame |
| M | Toggle a short SID tone for each quote. Sound starts off. |

Rewinding or changing days keeps the current pause setting. The speed on screen refers to scroll speed. At the default 2X, one five-minute bar passes about every 2.56 seconds in PAL or 2.14 seconds in NTSC, apart from a short hold at each restart.

## Read the screen

- The large number is the last completed close. The change at top right is measured from the session open. High and low cover only the bars seen so far.
- The tape compares each close with the preceding close. For the first bar, the reference is that day's open. Arrows show direction. A yellow dash means unchanged. The new quote enters on the right as the main price updates.
- Each candle compares that bar's close with its own open. A wick shows the high and low. As many as 33 bars fit on screen. The time on the left is the oldest visible bar's start.
- The chart scale uses the entire day's price range to keep the axis still. This reveals the approximate range ahead of time and would bias a blind trading test.
- The input timestamps in bars/ are UTC bar starts. The generator converts them to New York time with daylight saving adjustments. Quotes are rounded to cents, with halves rounded up. Changes are computed from those displayed prices. Candle shapes and direction use the original values.

## Build

Use Python 3.10 or later with a time zone database and the ACME 6502 assembler on PATH. Run from this directory or the extracted source folder.

```sh
python3 build.py
```

This creates SPY-Tape64.prg and SPY-Tape64.crt. No Python packages are needed on systems with time zone data installed. ACME 0.96.4 and VICE 3.9 were used for testing. No ROM files are included.

- build.py reads the three CSVs, draws the custom character sets, encodes the price tables, runs ACME and packages the cartridge.
- ticker.asm is the 6510 program. Raster interrupts switch character sets between the quote, chart and tape. The tape also uses the VIC-II horizontal scroll register.
- cart.asm is the cartridge startup code. It copies the same program into RAM, disables the cartridge and jumps to the program.
- [bars/](bars/) holds the three SPY data files. Each row contains a timestamp and the open, high, low and close.

The layout is sized for these three complete SPY sessions. To try other dates, edit the dates list in build.py and add matching CSVs with the same columns. The builder checks for exactly 78 regular-session rows per file. Prices must fit three whole digits, tape moves must fit one whole digit, and the generated candle tiles must fit a character set. Some days will need a different scale or layout.

## Checks

Both formats were booted in PAL and NTSC VICE. Keyboard checks covered all six controls in both video standards. The PAL program's screen memory was checked across the complete loop against all 234 input bars, including the return to the starting quote. The SID toggle was checked with emulator audio disabled. Physical hardware was not tested.
