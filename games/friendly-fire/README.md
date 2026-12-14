# Friendly Fire

**Local two-player prototype · v0.1** — [Download the PRG](friendly-fire.prg) · [Assembly source](friendly-fire.asm) · [CPU tests](verify.py)

![Scripted two-player run rendered from C64 memory](play.gif)

## Play on one machine

Run `x64sc -autostart friendly-fire.prg` from this directory at normal speed. Press **Space** for keyboard or **F3** for two joysticks. F3 uses the emulated C64 function key.

| Pilot | Left / right | Hold to fire | Joystick |
| --- | --- | --- | --- |
| Cyan, upper ship | A / D | W | Port 1 |
| Coral, lower ship | J / L | I | Port 2 |

Press **R** to restart or **Q** to return to the title. Release those keys after pressing. If simultaneous keys drop out, check keyboard rollover and VICE joystick mappings.

Four drones descend in separate bands. Each pilot has one shot in flight. A kill scores one point. If both shots hit the same drone on the same tick, odd ticks favour coral and even ticks favour cyan. The pilots can cross freely. Three breaches end the shared run. Each new wave increases descent speed until wave 17. The wave counter caps at 99. Scores are local to each run.

## Build and verify

From this directory with ACME and Python 3 installed, run the following commands. Only the tests need py65.

```sh
acme -l symbols friendly-fire.asm
python3 -m pip install py65
python3 verify.py
```

The harness executes the built PRG, simulates CIA inputs and advances the raster wait at nominal 50 and 60 Hz. With seed `$B7`, the recorded four-wave run reached wave 5 in 288 ticks with eight points per pilot and three shields. Both runs matched byte for byte at every simulation tick. The tests also cover joystick equivalence, contested kills, game over, restart and return to title.

The GIF reconstructs video memory every fourth tick. Actual VIC-II timing, keyboard rollover, SID audio and joystick behaviour still need a VICE and hardware playtest. Networking is planned.

## Design goals

Alien formations descend in waves. Each pilot moves horizontally and fires independently. A breach costs the team one shared defence. At zero defences the run ends for both players. Each pilot keeps the points earned from their own kills.

The first playtest should answer one question. Do you cover the gap on your partner's side or chase a high-value target? Once ordinary waves are fun, try a bounty that requires hits from both players and awards the bonus to the pilot who lands the last hit. 

## Engineering constraints

- **Baseline hardware.** Target an unaccelerated, roughly 1 MHz C64 with 64 KB RAM. No RAM expansion or turbo mode required. Start with a loadable PRG and use ACME to assemble the 6510 source. Reserve cartridge packaging for hardware testing.
- **Graphics and sound.** Start with VIC-II sprites for the pilots and character graphics for the formation. Budget the eight hardware sprites before considering multiplexing. Keep SID effects short and measure frame time during the busiest wave with serial traffic active.
- **Controls.** Support both joystick ports for local play and a keyboard layout that works without a numeric keypad. Convert device input to the same left, right and fire bits for local play, network play and replays.
- **Timing.** Start at 30 simulation ticks per second. Schedule ticks independently of PAL and NTSC display refresh. Use integer arithmetic, a shared random seed and a fixed collision order. Rendering and sound must never advance game state.
- **Networking.** Aim for 2400 baud minimum and 9600 preferred. Both are targets pending measurement. Never require a network connection for local play.

## Serial interfaces

| Platform | First connection to test |
| --- | --- |
| Two VICE instances | Emulated SwiftLink at `$DE00` on each, connected through a local TCP relay |
| C64 Ultimate | Built-in modem in SwiftLink mode, dialing the relay |
| Original C64 with SwiftLink | Expansion-port ACIA and external modem |
| Original C64 with WiModem | User port with UP9600 support and hardware handshaking at 9600 baud |

Keep the SwiftLink and user-port drivers behind one byte-stream interface. Check for I/O conflicts before enabling the ACIA. A physical SwiftLink occupies the expansion port, so test it with the PRG first. Prioritize the user-port path for a standalone game cartridge.

### Traffic budget

With 8N1 framing each byte uses ten serial bits. At 30 updates per second the theoretical budget **per direction** is eight bytes per update at 2400 baud and 32 at 9600. A three-byte trial packet containing a sequence number, input bits and a checksum uses 90 bytes per second. Measure framing, escaping, acknowledgement and recovery overhead before committing to a minimum speed.

Exchange inputs and simulate both pilots locally. Agree on protocol version, player assignments, starting tick and seed before play. Buffer inputs, compare periodic state checksums and pause on missing input or divergence. Test packet boundaries, sequence wraparound, jitter and disconnects. Measure response time as well as throughput.

## Development milestones

The first two milestones passed CPU-level tests. Live playtesting remains open.

- [x] **1. Local controls.** Move and fire both pilots simultaneously on one C64. Verify independent controls and restart without resetting the machine.
- [x] **2. Playable waves.** Add formations, collisions, shared defences, individual scores and SID effects. Play through a wave and a game over. Verify each kill scores once.
- [ ] **3. Deterministic replay.** Record both input streams and the seed. Replay under PAL and NTSC in VICE and compare state checksums, final scores and ending tick.
- [ ] **4. LINK64.** Connect two VICE instances through the relay. Measure round-trip time, serial errors and stalls at both target speeds. Synchronize two sprites before running a full match. Verify that a dropped connection leaves both clients in a defined state.
- [ ] **5. Lobby and records.** Pair callsigns in a C64 waiting room. Have the server replay recorded inputs to calculate ranked scores. Reject incomplete or divergent runs. Store results in SQLite and publish individual and team standings on a simple HTML page.
- [ ] **6. Hardware validation.** Test Ultimate against VICE, then an original C64 against each. Record machine, video standard, interface, baud rate, input delay and checksum results. Test cartridge coexistence separately.

**Next check** — play the same input recording in PAL and NTSC VICE and compare state against the CPU harness.

[Back to C64 Lab](../../README.md)
