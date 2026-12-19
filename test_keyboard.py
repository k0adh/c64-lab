"""Run with python -m unittest test_keyboard."""
import asyncio
import unittest
from unittest.mock import patch
import vice_keys
from mcp_server import server


class KeyboardTests(unittest.TestCase):
    def test_tools(self):
        names = {tool.name for tool in asyncio.run(server.list_tools())}
        self.assertTrue({"c64_keyboard", "run_smoke_test"} <= names)

    def test_input(self):
        with patch.object(vice_keys, "_run") as run, patch("time.sleep"):
            vice_keys._type(vice_keys._keys('PRINT "HI"\r\n'))
            keys = [call.args[2] for call in run.call_args_list]
            self.assertEqual(keys, [*"print", "space", "quotedbl", "h", "i", "quotedbl", "Return"])
            for call, key in zip(run.call_args_list, keys):
                self.assertEqual(call.args, ("xdotool", "keydown", key, "sleep", "0.08", "keyup", key))
            run.reset_mock()
            vice_keys._type("")
            run.assert_not_called()

    def test_bounds(self):
        for bad in ("a"*121, "\n"*9, "\x00", "é"):
            with self.assertRaises(ValueError):
                vice_keys.screen(bad, True)

    @unittest.skipUnless(__import__("os").getenv("VICE_LIVE") == "1", "requires VICE")
    def test_live(self):
        from pathlib import Path
        self.addCleanup(vice_keys.close)
        vice_keys.screen("A=6\n", restart=True)
        png = vice_keys.screen("PRINT A*7\n")
        Path("keyboard-check.png").write_bytes(png)
        print("Inspect keyboard-check.png for 42 followed by READY.")

    def test_rom_lookup(self):
        import os
        with patch.dict(os.environ, HOME="/home/vice", CONTROL_PLANE_API_KEY="dummy"), \
                patch.object(vice_keys, "_worker", None), \
                patch.object(vice_keys.sp, "Popen", side_effect=OSError("probe")) as spawn:
            with self.assertRaisesRegex(OSError, "probe"):
                vice_keys.screen()
            env = spawn.call_args.kwargs["env"]
            self.assertEqual(env["HOME"], "/home/vice")
            self.assertNotIn("CONTROL_PLANE_API_KEY", env)
        with patch.dict(os.environ, HOME="/home/vice"), \
                patch.object(vice_keys.sp, "Popen", side_effect=OSError("probe")):
            with self.assertRaisesRegex(OSError, "probe"):
                vice_keys._serve()
            self.assertEqual(os.environ["HOME"], "/home/vice")
