"""One private X display per MCP server. Also runs as the display worker."""
import atexit
import base64
import json
import os
from pathlib import Path
import select
import subprocess as sp
import sys
import tempfile
import threading
import time

_lock = threading.Lock()
_worker = None


def _keys(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if text.count("\n") > 8 or len(text) > 120 or any(c != "\n" and not " " <= c <= "~" for c in text):
        raise ValueError("Use up to 120 printable ASCII characters with up to 8 newlines.")
    return text.lower()


def _run(*args):
    return sp.check_output(args, timeout=10, stderr=sp.DEVNULL)


def _type(text):
    for i, line in enumerate(text.split("\n")):
        if i:
            _run("xdotool", "key", "Return")
            time.sleep(0.25)
        if line:
            _run("xdotool", "type", "--delay", "85", "--", line)


def _serve():
    with tempfile.TemporaryDirectory() as home:
        os.environ.update(HOME=home, GSETTINGS_BACKEND="memory")
        with sp.Popen(["x64sc", "+sound", "-keymap", "0"], cwd=home, stdin=sp.DEVNULL,
                      stdout=sp.DEVNULL, stderr=sp.DEVNULL) as vice:
            try:
                window = _run("xdotool", "search", "--sync", "--onlyvisible",
                              "--limit", "1", "--class", "(x64sc|vice)").strip()
                time.sleep(4)
                while select.select([sys.stdin], [], [], 900)[0]:
                    line = sys.stdin.readline()
                    if not line:
                        break
                    if vice.poll() is not None:
                        raise RuntimeError("VICE exited")
                    _run("xdotool", "windowfocus", window.decode())
                    _type(_keys(json.loads(line)))
                    time.sleep(0.6)
                    png = _run("import", "-window", "root", "png:-")
                    print(base64.b64encode(png).decode(), flush=True)
            finally:
                if vice.poll() is None:
                    vice.terminate()
                    try:
                        vice.wait(timeout=3)
                    except sp.TimeoutExpired:
                        vice.kill()


def _stop():
    global _worker
    if _worker:
        _worker.stdin.close()
        try:
            _worker.wait(timeout=6)
        except sp.TimeoutExpired:
            import signal
            try:
                os.killpg(_worker.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            _worker.wait()
        _worker.stdout.close()
        _worker = None


@atexit.register
def close():
    with _lock:
        _stop()


def screen(text="", restart=False):
    global _worker
    text = _keys(text)
    with _lock:
        if restart:
            _stop()
        if _worker is None:
            env = {k: os.environ[k] for k in ("PATH", "LANG", "XDG_RUNTIME_DIR")
                   if k in os.environ}
            _worker = sp.Popen(
                ["xvfb-run", "-a", "-s", "-screen 0 960x720x24 -nolisten tcp",
                 sys.executable, str(Path(__file__).resolve())],
                stdin=sp.PIPE, stdout=sp.PIPE, start_new_session=True, env=env)
        try:
            _worker.stdin.write(json.dumps(text).encode() + b"\n")
            _worker.stdin.flush()
            if not select.select([_worker.stdout], [], [], 45)[0]:
                raise TimeoutError("VICE keyboard timed out")
            data = base64.b64decode(_worker.stdout.readline().strip(), validate=True)
            if not data.startswith(b"\x89PNG\r\n\x1a\n"):
                raise RuntimeError("Keyboard session ended. Check xdotool, import and VICE logs, then retry.")
            return data
        except Exception:
            _stop()
            raise


if __name__ == "__main__":
    _serve()
