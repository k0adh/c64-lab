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
    return sp.check_output(args, timeout=10, stderr=None)


_SYMBOLS = dict(zip(
    " !\"#$%&'()*+,-./:;<=>?@[\\]^_\x60{|}~\n",
    ("space exclam quotedbl numbersign dollar percent ampersand apostrophe "
     "parenleft parenright asterisk plus comma minus period slash colon "
     "semicolon less equal greater question at bracketleft backslash "
     "bracketright asciicircum underscore grave braceleft bar braceright "
     "asciitilde Return").split(), strict=True))


def _type(text):
    # Hold through multiple emulated keyboard scans, then allow release.
    for char in text:
        key = _SYMBOLS.get(char, char)
        _run("xdotool", "keydown", key, "sleep", "0.08", "keyup", key)
        time.sleep(0.30 if char == "\n" else 0.06)


def _window(vice):
    # Only VICE runs on this private display. GTK class names vary by build.
    deadline = time.monotonic() + 20
    seen = []
    while time.monotonic() < deadline:
        if vice.poll() is not None:
            raise RuntimeError(f"VICE exited before opening its window (status {vice.returncode})")
        found = sp.run(["xdotool", "search", "--onlyvisible", "--maxdepth", "1",
                        "--name", ".+"], stdout=sp.PIPE, timeout=3, text=True)
        seen = found.stdout.split()
        candidates = []
        for wid in seen:
            try:
                geometry = _run("xdotool", "getwindowgeometry", "--shell", wid)
                fields = dict(row.split("=", 1) for row in geometry.decode().splitlines() if "=" in row)
                w, h = int(fields["WIDTH"]), int(fields["HEIGHT"])
                if w >= 300 and h >= 200:
                    candidates.append((w*h, wid))
            except (sp.CalledProcessError, KeyError, ValueError):
                continue  # transient window disappeared
        if candidates:
            return max(candidates)[1]
        time.sleep(0.25)
    raise TimeoutError(f"No visible VICE window after 20s. Last window IDs: {seen}")


def _serve():
    with tempfile.TemporaryDirectory() as workdir:
        os.environ["GSETTINGS_BACKEND"] = "memory"
        with sp.Popen(["x64sc", "+sound"], cwd=workdir, stdin=sp.DEVNULL,
                      stdout=sys.stderr, stderr=None) as vice:
            try:
                _window(vice)
                time.sleep(4)
                while select.select([sys.stdin], [], [], 900)[0]:
                    line = sys.stdin.readline()
                    if not line:
                        break
                    if vice.poll() is not None:
                        raise RuntimeError("VICE exited")
                    _run("xdotool", "windowfocus", _window(vice))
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
            env = {k: os.environ[k] for k in ("PATH", "LANG", "HOME", "XDG_RUNTIME_DIR",
                                            "XDG_DATA_HOME", "XDG_CONFIG_HOME", "XDG_DATA_DIRS")
                   if k in os.environ}
            _worker = sp.Popen(
                ["xvfb-run", "-a", "-s", "-screen 0 960x720x24 -nolisten tcp",
                 sys.executable, str(Path(__file__).resolve())],
                stdin=sp.PIPE, stdout=sp.PIPE, start_new_session=True, env=env)
        try:
            _worker.stdin.write(json.dumps(text).encode() + b"\n")
            _worker.stdin.flush()
            if not select.select([_worker.stdout], [], [], 65)[0]:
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
