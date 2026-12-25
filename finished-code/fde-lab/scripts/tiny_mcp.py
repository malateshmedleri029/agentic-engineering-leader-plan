from mcp.server import MCPServer

server = MCPServer("tiny")


@server.tool()
def add_days(start: int, days: int) -> int:
    """Add a number of days to a day number."""
    return start + days


if __name__ == "__main__":
    server.run(transport="streamable-http", json_response=True, stateless_http=True)
