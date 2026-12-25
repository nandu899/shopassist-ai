import sys
import json

from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]

SERVER_PARAMS = StdioServerParameters(
    command=sys.executable,
    args=["-m", "mcp_server.server"],
    cwd=str(ROOT)
)

ALLOWED_TOOLS = {
    "check_inventory",
    "search_policy"
}


async def discover_tools():

    async with Client(
        stdio_client(SERVER_PARAMS)
    ) as client:

        result = await client.list_tools()

        return [
            {
                "name": tool.name,
                "description": tool.description,
                "input_schema": tool.input_schema
            }
            for tool in result.tools
            if tool.name in ALLOWED_TOOLS
        ]


async def call_mcp_tool(
    tool_name: str,
    arguments: dict
):

    if tool_name not in ALLOWED_TOOLS:
        raise PermissionError("Tool is not permitted")

    async with Client(
        stdio_client(SERVER_PARAMS)
    ) as client:

        result = await client.call_tool(
            tool_name,
            arguments
        )

        if result.is_error:
            raise RuntimeError("MCP tool execution failed")

        text = "".join(
            block.text
            for block in result.content
            if block.type == "text"
        )

        return json.loads(text)