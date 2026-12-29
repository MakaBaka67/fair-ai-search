import asyncio
import sys
import os
import tempfile
import json
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check(path, expected):
    params = StdioServerParameters(command=sys.executable, args=["fair_mcp.py", path, "--audit", str(log)])
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as client:
            await client.initialize()
            tools = (await client.list_tools()).tools
            assert [t.name for t in tools] == ["fair_search"]
            assert tools[0].annotations.readOnlyHint is True
            assert tools[0].annotations.openWorldHint is False
            response = await client.call_tool("fair_search", {"terms": ["microphone", "hanging"]})
            assert not response.isError
            data = response.structuredContent
            assert data["status"] == expected, data
            assert [r["id"] for r in data["ranked"]] == (
                ["Demo D", "Demo A"] if expected == "complete" else [])
            event = json.loads(log.read_text().splitlines()[-1])
            assert event == {"tool": "fair_search", "status": expected}
            marked = await client.call_tool("fair_search", {
                "terms": ["microphone", "hanging"], "protocol": "fair-v1"})
            assert marked.structuredContent == data
            assert json.loads(log.read_text().splitlines()[-1]) == {**event, "marked": True}
            print("MCP OK", expected)


async def discovery(live=False):
    sources = ["wikipedia", "wikidata", "crossref"] if live else ["tavily", "brave"]
    network = {k: v for k, v in os.environ.items() if live and k.lower() in
               ("https_proxy", "no_proxy", "ssl_cert_file", "ssl_cert_dir")}
    params = StdioServerParameters(command=sys.executable,
                                   args=["fair_mcp.py", "--providers", *sources],
                                   env={**network, "BRAVE_SEARCH_API_KEY": "", "TAVILY_API_KEY": ""})
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as client:
            await client.initialize()
            assert {t.name for t in (await client.list_tools()).tools} == {"fair_search", "fair_discover"}
            r = await client.call_tool("fair_discover", {"query": "Shure SM58"})
            data = r.structuredContent
            assert not r.isError and data["ranked"] == []
            print("MCP discovery", data["status"], len(data["leads"]), data["steps"])
            if live:
                assert data["status"] == "discovery_only" and data["leads"]
            else:
                assert data["status"] == "blocked" and data["missing"]


with tempfile.TemporaryDirectory() as tmp:
    log = Path(tmp) / "calls.jsonl"
    asyncio.run(check("examples/policy.json", "complete"))
    asyncio.run(check("examples/missing.json", "blocked"))
    asyncio.run(discovery("--live" in sys.argv))
