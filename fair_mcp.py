"""Local stdio adapter. Only the operator selects the policy path."""
import sys
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from fair import search

server = FastMCP("Project FAIR")
policy = Path(__file__).parent / "examples/policy.json"


@server.tool()
def fair_search(terms: list[str]) -> dict[str, object]:
    """Match all feature tags in local records. Demo data is fictional. Never recommend on blocked status."""
    return search(policy, terms)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        policy = Path(sys.argv[1])
    server.run(transport="stdio")
