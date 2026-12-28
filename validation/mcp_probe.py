"""Exercise the compiled pipe with a real local MCP SDK. No client settings."""

import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters, stdio_client


async def exercise(root, modern, inspect):
    server = StdioServerParameters(
        command=str(root / "bin" / "hardlight"),
        args=["mcp"] + (["--root", str(root / "tests" / "fixtures")] if inspect else []),
        env={},
    )
    async with stdio_client(server) as channels:
        async with ClientSession(*channels, read_timeout_seconds=8) as session:
            if modern:
                reply = await session.discover()
                assert "2026-07-28" in reply.supported_versions
            else:
                reply = await session.initialize()
                assert reply.protocol_version == "2025-11-25"
            page = await session.list_tools()
            names = [tool.name for tool in page.tools]
            assert len(names) == (5 if inspect else 4) and ("hardlight_inspect" in names) == inspect
            assert all(tool.input_schema["type"] == "object" for tool in page.tools)
            tests = [
                ("hardlight_reference", {"topic": "style", "style": "quiet-craft"}),
                ("hardlight_direction", {"mode": "rehearse", "brief": "Keep people from sending money twice."}),
                ("hardlight_contrast", {"pairs": [{"foreground": "#fff", "background": "#000", "role": "text"}]}),
                ("hardlight_navigation", {"pages": [{"id": "a", "label": "A", "links": []}], "tasks": []}),
            ]
            if inspect:
                tests.append(("hardlight_inspect", {"root": ".", "max_files": 1}))
            for name, payload in tests:
                result = await session.call_tool(name, payload)
                data = json.loads(result.content[0].text)
                assert not result.is_error and data["ok"], (name, data.get("error"))
                if name == "hardlight_direction":
                    assert data["intent"]["high_consequence"]
                if name == "hardlight_inspect":
                    assert data["coverage"]["files_read"] == 1
            invalid = await session.call_tool("hardlight_contrast", {"pairs": []})
            assert invalid.is_error and not json.loads(invalid.content[0].text)["ok"]
            await session.send_ping()
            print(
                json.dumps(
                    {
                        "transport": "stdio",
                        "protocol": "2026-07-28" if modern else "2025-11-25",
                        "scoped": inspect,
                        "discovered": names,
                        "called": len(tests),
                        "error_control": True,
                    }
                )
            )


async def main():
    root = Path(sys.argv[1]).resolve(strict=True)
    for modern in [False, True]:
        for scoped in [False, True]:
            await exercise(root, modern, scoped)


if __name__ == "__main__":
    asyncio.run(main())
