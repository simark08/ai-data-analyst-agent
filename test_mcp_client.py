import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    params = StdioServerParameters(command=sys.executable, args=["mcp_server.py"])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("Tools:", [t.name for t in tools.tools])

            schema = await session.call_tool("get_database_schema", {})
            print("\nSchema:\n", schema.content[0].text[:300], "...")

            good = await session.call_tool(
                "run_sql_query",
                {"sql": "SELECT winner, COUNT(*) AS wins FROM matches GROUP BY winner ORDER BY wins DESC LIMIT 3"},
            )
            print("\nSELECT result:", good.content[0].text)

            bad = await session.call_tool("run_sql_query", {"sql": "DROP TABLE matches"})
            print("\nDROP attempt:", bad.content[0].text)


asyncio.run(main())