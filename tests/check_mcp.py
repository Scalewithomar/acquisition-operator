"""Optional real MCP handshake and all seven calls over stdio."""

import asyncio, sys, json
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    root = Path(__file__).resolve().parents[1]
    f = root / "skills/acquisition-operator/scripts/mcp_server.py"
    params = StdioServerParameters(command=sys.executable, args=["-B", str(f)])

    def data(name):
        return json.loads((root / "examples" / name).read_text())

    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            tools = await s.list_tools()
            assert len(tools.tools) == 7
            for name, args in [
                ("catalog", {}),
                (
                    "presales_review",
                    dict(
                        business=data("business.json"),
                        accounts=data("seeds.json"),
                        pages=[],
                        crm=[],
                        suppressions=[],
                    ),
                ),
                ("team_plan", dict(command="run-team", case="saas")),
                ("exercise", dict(case="agency")),
                ("scenarios", dict(brief=data("brief.json"))),
                ("assessment", dict(ratings=data("reviewer.json"))),
                (
                    "audit_organizations",
                    dict(
                        records=data("seeds.json"),
                        evidence=data("evidence.json"),
                        as_of="2026-01-10",
                        suppressions=[],
                        crm=[],
                    ),
                ),
            ]:
                reply = await s.call_tool(name, args)
                assert not reply.isError, reply
                print(name, "passed")


if __name__ == "__main__":
    asyncio.run(main())
