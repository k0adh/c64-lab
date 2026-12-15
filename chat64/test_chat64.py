import asyncio
import io
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

import gateway as g
from build import build


class Tests(unittest.IsolatedAsyncioTestCase):
    def test_prg(self):
        self.assertEqual(build(Path("chat64.bas").read_text()), Path("chat64.prg").read_bytes())

    async def test_wire(self):
        async with await asyncio.start_server(lambda r,w: g.serve(r,w,b"1234"), "127.0.0.1", 0) as s:
            for auth, expected in [(b"AUTH BAD", b"DENIED"), (b"AUTH 1234", b"OK")]:
                r,w = await asyncio.open_connection(*s.sockets[0].getsockname())
                w.write(auth + b"\rHELLO, AVA!\r")
                self.assertEqual(await r.readuntil(b"\4"), expected+b"\4")
                if expected == b"OK":
                    self.assertEqual(await r.readuntil(b"\4"), b"ECHO> HELLO, AVA!\4")
                else:
                    self.assertEqual(await r.read(), b"")
                w.close()
                await w.wait_closed()

    def test_pages(self):
        frames = g.pages("Hi\x04\x93" + "z"*800)
        self.assertGreater(len(frames), 1)
        self.assertTrue(all(len(p)<180 and '\4' not in p for p in frames))
        self.assertTrue(frames[0].endswith('/MORE'))

    @patch.dict(os.environ, {}, clear=True)
    @patch("urllib.request.urlopen")
    async def test_providers(self, call):
        session = g.Session()
        self.assertIn("UNCONFIGURED", await session.reply("/GROK"))
        for mode,(prefix,url) in g.PROVIDERS.items():
            os.environ[prefix+"_API_KEY"] = "secret"
            os.environ[prefix+"_MODEL"] = "test"
            self.assertIn("READY", await session.reply(mode))
            claude = mode == "/CLAUDE"
            response = {"content":[{"type":"text","text":"yes"}]} if claude else {
                "choices":[{"message":{"content":"yes"}}]}
            for count in (1,3):
                call.return_value = io.BytesIO(json.dumps(response).encode())
                self.assertEqual(await session.reply("TEST"), "YES")
                req = call.call_args.args[0]
                self.assertEqual(req.full_url,url)
                self.assertEqual(req.get_header("X-api-key" if claude else "Authorization"),
                                 "secret" if claude else "Bearer secret")
                self.assertEqual(len(json.loads(req.data)["messages"]),count + (not claude))
        await session.reply("/NEW")
        self.assertFalse(session.history)
        call.side_effect = OSError()
        self.assertIn("API ERROR",await session.reply("TEST"))
