from mcp.server.fastmcp import FastMCP

from db import get_schema, run_query

mcp = FastMCP("ipl-analyst")


@mcp.tool()
def get_database_schema() -> str:
    """Return every table and column in the IPL database."""
    return get_schema()


@mcp.tool()
def run_sql_query(sql: str) -> str:
    """Run one read-only SELECT query on the IPL database and return the rows as JSON."""
    try:
        result = run_query(sql)
        return result.to_json(orient="records")
    except Exception as error:
        return f"Error: {error}"


if __name__ == "__main__":
    mcp.run()