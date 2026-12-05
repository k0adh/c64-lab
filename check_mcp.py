"""Call the C64 Lab MCP server and save the returned image."""

import argparse
import asyncio
import base64
from datetime import timedelta
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import ImageContent, TextContent


async def check(output: Path) -> None:
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).resolve().with_name("mcp_server.py"))],
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write, read_timeout_seconds=timedelta(seconds=45)) as session:
            await session.initialize()
            result = await session.call_tool("run_smoke_test", {})

    if result.isError:
        message = "\n".join(item.text for item in result.content if isinstance(item, TextContent))
        raise SystemExit(message or "The MCP smoke test failed.")

    for item in result.content:
        if isinstance(item, ImageContent) and item.mimeType == "image/png":
            output.write_bytes(base64.b64decode(item.data, validate=True))
            print(f"Screenshot: {output}")
            return
    raise SystemExit("The MCP tool did not return a PNG.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Where to save the returned PNG")
    asyncio.run(check(parser.parse_args().output))
