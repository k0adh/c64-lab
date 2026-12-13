"""Expose the C64 Lab smoke test over MCP stdio."""

import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from mcp.server.fastmcp import FastMCP, Image
from mcp.server.fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations
from vice_keys import screen

REPO = Path(__file__).resolve().parent
server = FastMCP("C64 Lab")


@server.tool(
    title="Run C64 smoke test",
    annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=False),
)
def run_smoke_test() -> Image:
    """Run the headless HELLO VICE smoke test and return its C64 screenshot."""
    with TemporaryDirectory(prefix="c64-mcp-") as workspace:
        env = dict(os.environ, TMPDIR=workspace)
        env.pop("CONTROL_PLANE_API_KEY", None)

        try:
            run = subprocess.run(
                [str(REPO / "smoke-test.sh")],
                cwd=REPO,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                errors="replace",
                timeout=40,
            )
        except subprocess.TimeoutExpired as exc:
            raise ToolError("The C64 smoke test timed out.") from exc
        except OSError as exc:
            raise ToolError(f"Could not start smoke-test.sh: {exc}") from exc

        if run.returncode:
            output = run.stdout.strip()[-8000:]
            raise ToolError(output or f"Smoke test exited with status {run.returncode}.")

        _, label, filename = run.stdout.rstrip().rpartition("Screenshot: ")
        screenshot = Path(filename).resolve()
        if not label or not screenshot.is_relative_to(Path(workspace).resolve()):
            raise ToolError("The smoke test did not report a screenshot in its output directory.")

        try:
            return Image(data=screenshot.read_bytes(), format="png")
        except OSError as exc:
            raise ToolError(f"Could not read the C64 screenshot: {exc}") from exc


@server.tool(title="Type on C64 and see the screen")
def c64_keyboard(text: str = "", restart: bool = False) -> Image:
    """Type into one shared live VICE session. Empty text takes a screenshot.
    Use printable US ASCII (case folded), newline for RETURN, e.g. PRINT 6*7\n.
    Max 120 characters and 8 returns. Restart discards RAM. State expires after
    15 minutes idle or server restart. Only use with trusted users.
    """
    try:
        return Image(data=screen(text, restart), format="png")
    except (OSError, RuntimeError, ValueError) as exc:
        raise ToolError(str(exc)) from exc


if __name__ == "__main__":
    server.run(transport="stdio")
