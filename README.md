# C64 Lab

C64 Lab builds original Commodore 64 games in BASIC and 6510 assembly. We use VICE for playtesting and a Debian host for remote emulator checks over the Model Context Protocol (MCP). Our hardware targets are the Commodore 64 Ultimate and the original C64.

**[SILICA-64](silica-64/README.md)** explores offline neural inference on a stock 6510 with 64 KiB of RAM and up to 1 MiB of cartridge ROM. The first planned experiment is handwritten digit recognition.

**[CHAT/64](chat64/)** connects a BASIC V2 terminal to ChatGPT, Claude and Grok through a Python serial gateway. Start with the offline echo test.

**[TAPE/64](tape64/)** replays three SPY sessions as a scrolling stock ticker with five-minute candlesticks. [Watch the VICE capture](tape64/SPY-Tape64.gif) or boot the [cartridge](tape64/SPY-Tape64.crt?raw=true).

## Play a game

Eight games and a [local two-player Friendly Fire prototype](games/friendly-fire/) are on [the main branch in games/](games/). With VICE installed, run this from the repository root.

```bash
x64sc -autostart games/night-shift.prg
```

Press Space to start. Use A/D to walk, W/S to climb, Space to vault and period to wait. Each move advances the clock. Bring the food back to the den before dawn.

| Game | Program | Source | Guide |
| --- | --- | --- | --- |
| Fidget Widget | [PRG](games/fidget-widget.prg) | [Assembly](games/fidget-widget/fidget-widget.asm) | [Controls and par verification](games/fidget-widget/) |
| Carrier Lock | [PRG](games/carrier-lock.prg) | [Assembly](games/carrier-lock/carrier-lock.asm) | [Controls and preview](games/carrier-lock/) |
| Night Shift | [PRG](games/night-shift.prg) | [Assembly](games/night-shift.asm) | [Controls and preview](games/night-shift.md) |
| One Breath | [PRG](games/one-breath.prg) | [Assembly](games/one-breath.asm) | [Controls and preview](games/one-breath.md) |
| Moon Drift | [PRG](games/moon-drift.prg) | [Assembly](games/moon-drift.asm) | |
| Midnight Express | [PRG](games/midnight-express.prg) | [BASIC](games/midnight-express.bas) and [sprite routine](games/runner.asm) | |
| Five Star | [PRG](games/five-star.prg) | [BASIC](games/five-star.bas) | |
| Star Snatch | [PRG](games/star-snatch.prg) | [BASIC](games/star-snatch.bas) | |

[Midnight Bandit](games/midnight-bandit.bas) is available as BASIC source only.

## Milestones reached

- **BASIC to VICE.** [The smoke test](smoke-test.sh) builds [hello.bas](hello.bas) with `petcat`, starts headless VICE under Xvfb and captures a PNG.
- **Remote emulator access.** The Debian MCP server exposes `run_smoke_test` and `c64_keyboard`. The authenticated tunnel connected and discovered the tool. The server returns a screenshot on success or diagnostic output on failure.
- **Interactive keyboard control.** All five keyboard tests passed on Debian with VICE 3.9, including the live test that sends BASIC commands across two calls. The [keyboard implementation](vice_keys.py) and [regression tests](test_keyboard.py) are on `main`.
- **Native game development.** The lab progressed from BASIC to ACME assembly, custom characters, VIC-II sprites and SID sound. Seven game binaries and their sources are now on `main`.
- **Playtesting and regression checks.** Night Shift playtesting led to WASD hints, quieter alley effects and a fix for walking through cats. A scripted 6502 run banked all 21 snacks over three nights. The Night Shift and One Breath previews reconstruct video memory with illustrative timing. Hardware verification is still outstanding.

## Roadmap

### Finish the development workflow

- [ ] Verify the smoke test from a fresh checkout and record the dependencies and expected screen. Add an automated check for the displayed text.
- [x] Merge VICE keyboard support into `main`.
- [ ] Verify the deployed `main` checkout through the tunnel. Confirm both tools are available and the live keyboard test shows `42` followed by `READY.`.
- [ ] Add an MCP tool to load a selected game PRG into VICE, send repeatable inputs and capture the result. Test it against a known game interaction.
- [ ] Check in the CPU regression tests and document reproducible builds for every game. Build and playtest Midnight Bandit.

### Test hardware and cartridge builds

- [ ] Check controls, sound and PAL/NTSC timing in VICE, on the C64 Ultimate and on an original C64. Record results per game.
- [ ] Package a game as a cartridge image, test it in VICE and on the Ultimate, then verify a physical cartridge on original hardware.

### Prototype network play

- [ ] **LINK64** — Test a SwiftLink serial connection between two VICE instances. Measure round-trip latency, check packet integrity and synchronize two sprites. Repeat with the Ultimate and VICE.
- [ ] **[Friendly Fire](games/friendly-fire/README.md)** — Local two-player waves and scoring are playable. Verify that both machines agree on game state.
- [ ] **Online lobby** — Pair players by callsign in a C64 waiting room. Validate scores on the server and publish a simple HTML leaderboard with individual and team results.

Other experiments include C development, GEOS and a text-mode browser.

## Build and test locally

To rebuild either of the two games with previews, run ACME from the games directory. Each source includes its own assets.

```bash
cd games
acme night-shift.asm
acme one-breath.asm
```

For the Debian smoke test, start at the repository root with `petcat`, `x64sc`, `xvfb-run`, `timeout` and the C64 ROMs available.

```bash
./smoke-test.sh
```

Open the PNG at the printed path and check for `HELLO VICE` followed by `READY.`. The script checks for a screenshot and the cycle limit. The text check is manual.

## Remote testing

### Start the MCP server on Debian

From the C64 Lab checkout, create a virtual environment and run the local MCP client. The emulator dependencies and ROMs are the same ones used by `./smoke-test.sh`.

```bash
sudo apt install python3-venv
python3 -m venv "$HOME/.venvs/c64-lab"
"$HOME/.venvs/c64-lab/bin/python" -m pip install -r requirements.txt
"$HOME/.venvs/c64-lab/bin/python" check_mcp.py "$HOME/c64-lab-mcp.png"
```

Open `~/c64-lab-mcp.png` and verify that it shows `HELLO VICE`. The client starts `mcp_server.py` over stdio and saves the image returned by the tool.

### Test the keyboard

Run `python -m unittest -v test_keyboard` in the virtual environment for the offline checks. For the live test, also install `xdotool` and ImageMagick's `import` command. Run `VICE_LIVE=1 python -m unittest -v test_keyboard` and check `keyboard-check.png` for `42` followed by `READY.`.

The `c64_keyboard` tool shares one VICE session across calls. Send empty text to inspect the screen. Setting `restart=True` discards the current session. The session expires after 15 minutes of inactivity.

### Connect the droplet to ChatGPT

Create a tunnel associated with your ChatGPT workspace in [Platform tunnel settings](https://platform.openai.com/settings/organization/tunnels). Install the [Linux tunnel client](https://github.com/openai/tunnel-client/releases/latest) on the droplet. Provide the tunnel runtime key locally, then configure the client from the C64 Lab checkout. [OpenAI Secure MCP Tunnel guide](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels)

```bash
read -rsp 'Tunnel runtime key: ' CONTROL_PLANE_API_KEY
echo
export CONTROL_PLANE_API_KEY
read -rp 'Tunnel ID: ' C64_TUNNEL_ID

tunnel-client init --sample sample_mcp_stdio_local --profile c64-lab \
  --tunnel-id "$C64_TUNNEL_ID" \
  --mcp-command "\"$HOME/.venvs/c64-lab/bin/python\" \"$PWD/mcp_server.py\""
tunnel-client doctor --profile c64-lab --explain
tunnel-client run --profile c64-lab
```

With the tunnel client running, add a private custom MCP server in ChatGPT Plugins, choose **Tunnel**, and select the same tunnel. For the server's authentication setting, choose **No authentication**. The private tunnel authenticates the connection. Create and install the plugin, then call `run_smoke_test` and verify the returned screenshot.
