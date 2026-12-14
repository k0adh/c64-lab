# Friendly Fire

**Status — design stage.** An original two-player arcade shooter for the Commodore 64. Both pilots defend the same planet, but only one can top the individual leaderboard. The first playable build will run locally on one machine.

## The game

Alien formations descend in waves. Each pilot moves horizontally and fires independently. A breach costs the team one shared defence. At zero defences the run ends for both players. Each pilot keeps the points earned from their own kills.

The first prototype should test one decision. Do you cover the gap on your partner's side or chase a high-value target? Once ordinary waves are fun, try a bounty that requires hits from both players and awards the bonus to the pilot who lands the last hit. Define and test a fair tie rule for simultaneous hits.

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

- [ ] **1. Local controls.** Move and fire both pilots simultaneously on one C64. Verify independent controls and restart without resetting the machine.
- [ ] **2. Playable waves.** Add formations, collisions, shared defences, individual scores and SID effects. Play through a wave and a game over. Verify each kill scores once.
- [ ] **3. Deterministic replay.** Record both input streams and the seed. Replay under PAL and NTSC in VICE and compare state checksums, final scores and ending tick.
- [ ] **4. LINK64.** Connect two VICE instances through the relay. Measure round-trip time, serial errors and stalls at both target speeds. Synchronize two sprites before running a full match. Verify that a dropped connection leaves both clients in a defined state.
- [ ] **5. Lobby and records.** Pair callsigns in a C64 waiting room. Have the server replay recorded inputs to calculate ranked scores. Reject incomplete or divergent runs. Store results in SQLite and publish individual and team standings on a simple HTML page.
- [ ] **6. Hardware validation.** Test Ultimate against VICE, then an original C64 against each. Record machine, video standard, interface, baud rate, input delay and checksum results. Test cartridge coexistence separately.

**First deliverable** — a two-player local PRG, its assembly source and build instructions in this directory. The first playtest should establish whether both pilots can manoeuvre and fire comfortably before adding enemies.

[Back to C64 Lab](../../README.md)
