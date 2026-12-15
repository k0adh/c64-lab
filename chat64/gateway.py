"""CHAT/64 single-user loopback relay. Python 3.10+, standard library."""
import asyncio
import hmac
import json
import os
import secrets
import textwrap
import unicodedata
import urllib.request

PROVIDERS = {
    "/CHATGPT": ("OPENAI", "https://api.openai.com/v1/chat/completions"),
    "/CLAUDE": ("ANTHROPIC", "https://api.anthropic.com/v1/messages"),
    "/GROK": ("XAI", "https://api.x.ai/v1/chat/completions"),
}
HELP = "/CHATGPT /CLAUDE /GROK /ECHO\n/NEW CLEAR CHAT  /MORE NEXT PAGE"
STYLE = "Reply briefly for a 40-column Commodore 64. Plain text. No Markdown. Display is uppercase only."


def ask(mode, turns):
    prefix, url = PROVIDERS[mode]
    key = os.getenv(prefix + "_API_KEY")
    model = os.getenv(prefix + "_MODEL")
    if not key or not model:
        raise ValueError("Missing configuration")
    headers = {"Content-Type": "application/json"}
    body = dict(model=model, messages=turns, max_tokens=512)
    if mode == "/CLAUDE":
        headers.update({"x-api-key": key, "anthropic-version": "2023-06-01"})
        body["system"] = STYLE
    else:
        headers["Authorization"] = "Bearer " + key
        body["messages"] = [dict(role="system", content=STYLE)] + turns
        if mode == "/CHATGPT":
            body["max_completion_tokens"] = body.pop("max_tokens")
    req = urllib.request.Request(url, json.dumps(body).encode(), headers)
    with urllib.request.urlopen(req, timeout=45) as result:
        data = json.load(result)
    if mode == "/CLAUDE":
        answer = '\n'.join(b["text"] for b in data["content"] if b["type"] == "text")
    else:
        answer = data["choices"][0]["message"]["content"]
    if not answer or not answer.strip():
        raise ValueError("Empty response")
    return answer[:4096]


def pages(answer):
    # Uppercase PETSCII printable subset. Never forward terminal controls.
    clean = unicodedata.normalize("NFKD", answer.upper())
    clean = ''.join(c if ' ' <= c <= ']' or c == '\n' else '?'
                    for c in clean if not unicodedata.combining(c))
    lines = []
    for line in clean.split('\n'):
        lines.extend(textwrap.wrap(line, 38) or [''])
    # Four rows per request keep each frame below the KERNAL receive buffer.
    return ['\r'.join(lines[i:i+4]) + ('\r/MORE' if i+4 < len(lines) else '')
            for i in range(0, len(lines), 4)]


class Session:
    def __init__(self):
        self.mode = "/ECHO"
        self.history = []
        self.pending = []

    async def reply(self, line):
        if line == "/MORE":
            return self.pending.pop(0) if self.pending else "END"
        if line == "/HELP":
            return HELP.replace('\n', '\r')
        if line in PROVIDERS or line == "/ECHO" or line == "/NEW":
            if line in PROVIDERS:
                prefix = PROVIDERS[line][0]
                if not all(os.getenv(prefix + suffix) for suffix in ("_API_KEY", "_MODEL")):
                    self.mode = "/ECHO"
                    self.history.clear()
                    self.pending.clear()
                    return "UNCONFIGURED - ECHO ACTIVE"
            if line != "/NEW":
                self.mode = line
            self.history.clear()
            self.pending.clear()
            return self.mode[1:] + " READY"
        if line.startswith("/") or not line:
            return "TRY /HELP"
        if self.mode == "/ECHO":
            answer = "ECHO> " + line
        else:
            turns = self.history[-10:] + [dict(role="user", content=line)]
            try:
                answer = await asyncio.wait_for(asyncio.to_thread(ask, self.mode, turns), 60)
            except (OSError, ValueError, KeyError, IndexError, TypeError, TimeoutError):
                return "API ERROR - CHECK MODEL, KEY OR QUOTA"
            self.history = turns + [dict(role="assistant", content=answer)]
        self.pending = pages(answer)
        return self.pending.pop(0)


async def send(writer, message):
    for byte in message.encode("ascii") + b'\x04':
        writer.write(bytes([byte]))
        await writer.drain()
        await asyncio.sleep(.012)


async def serve(reader, writer, code):
    session = Session()
    authenticated = False
    try:
        while True:
            frame = await asyncio.wait_for(reader.readuntil(b'\r'), 1800)
            line = frame[:-1].strip(b'\n ')
            if not authenticated:
                authenticated = hmac.compare_digest(line, b'AUTH ' + code)
                await send(writer, "OK" if authenticated else "DENIED")
                if not authenticated:
                    return
            elif len(line) > 120 or any(b < 32 or b > 93 for b in line):
                await send(writer, "INVALID INPUT")
            else:
                await send(writer, await session.reply(line.decode("ascii")))
    except (asyncio.IncompleteReadError, asyncio.LimitOverrunError, ConnectionError, TimeoutError):
        pass
    finally:
        writer.close()


async def main():
    code = secrets.token_hex(8).upper()
    server = await asyncio.start_server(lambda r, w: serve(r, w, code.encode()),
                                        "127.0.0.1", 6464, limit=128)
    print("CHAT/64  127.0.0.1:6464  LINK CODE", code, flush=True)
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
