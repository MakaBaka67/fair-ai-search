import asyncio
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check(path, expected):
    params = StdioServerParameters(command=sys.executable, args=["fair_mcp.py", path])
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as client:
            await client.initialize()
            response = await client.call_tool("fair_search", {"terms": ["microphone", "hanging"]})
            assert not response.isError
            data = response.structuredContent
            assert data["status"] == expected, data
            assert [r["id"] for r in data["ranked"]] == (
                ["Demo D", "Demo A"] if expected == "complete" else [])
            print("MCP OK", expected)


asyncio.run(check("examples/policy.json", "complete"))
asyncio.run(check("examples/missing.json", "blocked"))
