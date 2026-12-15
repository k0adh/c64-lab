# CHAT/64

A 40-column Commodore 64 terminal for ChatGPT (OpenAI API), Claude and Grok.
The BASIC V2 client uses KERNAL device 2. A Python 3.10+ gateway on your
host translates serial text into HTTPS API requests. No SDKs required.

## First contact

From this directory run `python3 gateway.py`. Leave it running and note the
random 16-character link code. No API keys are needed for this test.

In another terminal, from the same folder, try a network-enabled VICE build.

```sh
x64sc -userportdevice 2 -rsuserdev 0 -rsuserbaud 1200 +rsuserup9600 \
  -rsdev1 127.0.0.1:6464 +rsdev1ip232 -autostart chat64.prg
```

If your build uses different options, select Userport RS232/Modem, Serial 1,
1200 baud, raw TCP to 127.0.0.1:6464, IP232 and UP9600 off. See the
[VICE manual](https://vice-emu.sourceforge.io/vice_6.html). Use normal speed.
Type RUN if needed. Enter the code at LINK CODE using unshifted keys.
Expect OK. Type HELLO and expect ECHO> HELLO. If the link fails, check the
port, close VICE and start it again with the gateway already running.

## Connect a model

Set the matching pair of environment variables **only on the gateway**.
Use a model ID available to your API account for the indicated endpoint.
Restart the gateway and reconnect with the new code. API usage can be billed
separately from chat subscriptions. Configure only the providers you want.

| Command | Key | Model | API |
| --- | --- | --- | --- |
| /CHATGPT | OPENAI_API_KEY | OPENAI_MODEL | [Chat Completions](https://developers.openai.com/api/reference/) |
| /CLAUDE | ANTHROPIC_API_KEY | ANTHROPIC_MODEL | [Messages](https://platform.claude.com/docs/en/api/messages/create) |
| /GROK | XAI_API_KEY | XAI_MODEL | [Chat Completions](https://docs.x.ai/) |

Bash example for OpenAI, with the key hidden from shell history.

```bash
read -rsp 'OpenAI API key: ' OPENAI_API_KEY
echo
read -rp 'Chat Completions model ID: ' OPENAI_MODEL
export OPENAI_API_KEY OPENAI_MODEL
python3 gateway.py
```

Type /CHATGPT, wait for CHATGPT READY, then try WHAT IS 6 TIMES 7?
The gateway waits for a complete response before transmitting pages.
Choose a text model that can answer within 512 output tokens.

- /MORE retrieves the next four lines. /HELP lists commands.
- /NEW forgets the conversation. Selecting a provider or /ECHO also clears it.
- /QUIT closes the BASIC channel. Reconnect after 30 minutes idle.
- Use RETURN to send, DEL to edit. Input is uppercase, up to 120 characters.
  The display loses case and some punctuation. Check code before using it.

## Boundaries and verification

The code authenticates a connection for one gateway process lifetime.
Loopback serial traffic is plaintext. Keep port 6464 private. For a remote
gateway use SSH forwarding such as `ssh -NT -L 6464:127.0.0.1:6464 vice@vice-1`
from the VICE host. Never enter a provider key on the C64. Prompts and up to
five prior exchanges go to the selected provider. History lives in RAM.
There is no disk history, device enrollment or automatic code execution.

For physical hardware the target is a compatible user-port interface and a
trusted serial bridge to the gateway at 1200 8N1, no local echo, raw bytes.
Each request ends in CR. The first is AUTH followed by a space and the code.
Replies use CR between rows and EOT (04 hex) at the end. The client pulls
additional pages to keep each frame below 180 bytes.

Rebuild with `python3 build.py` (tokenizer limited to this listing).
Run `python3 -m unittest -v` for TCP authentication, echo, framing, build
reproducibility and simulated provider calls. Live API billing, end-to-end
VICE serial operation and physical hardware still need validation.
