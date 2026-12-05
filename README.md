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

### Start the MCP server on Debian

From the C64 Lab checkout, create a virtual environment and run the local MCP client. The emulator dependencies and ROMs are the same ones used by `./smoke-test.sh`.

```bash
sudo apt install python3-venv
python3 -m venv "$HOME/.venvs/c64-lab"
"$HOME/.venvs/c64-lab/bin/python" -m pip install -r requirements.txt
"$HOME/.venvs/c64-lab/bin/python" check_mcp.py "$HOME/c64-lab-mcp.png"
```

Open `~/c64-lab-mcp.png` and verify that it shows `HELLO VICE`. The client starts `mcp_server.py` over stdio and saves the image returned by the tool.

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

## Later experiments

- Try C and 6510 assembly alongside BASIC.
- Extend the MCP connection so a coding assistant can load programs, send input, and inspect VICE.
- Explore GEOS and a text-mode browser.
