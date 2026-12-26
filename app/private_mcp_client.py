import sys
import json

from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.database.connection import get_db_path
PRIVATE_TOOLS = {
    "check_refund",
    "get_order",
    "check_return"
}


def get_server_params(customer_id: str):

    if not customer_id:

        raise PermissionError(
            "Customer identity required"
        )

    return StdioServerParameters(

        command=sys.executable,

        args=[
            "-m",
            "mcp_server.private_server"
        ],

        cwd=str(ROOT),

        env={
            "SHOPASSIST_CUSTOMER_ID":
                customer_id,

            "SHOPASSIST_DB_PATH":
                str(get_db_path())
        }
    )


async def discover_private_tools(
    customer_id: str
):

    params = get_server_params(customer_id)

    async with Client(
        stdio_client(params)
    ) as client:

        result = await client.list_tools()

        return [
            tool.name
            for tool in result.tools
            if tool.name in PRIVATE_TOOLS
        ]


async def call_private_mcp_tool(
    tool_name: str,
    arguments: dict,
    customer_id: str
):

    if tool_name not in PRIVATE_TOOLS:

        raise PermissionError(
            "Tool is not authorized"
        )

    # Only an order ID is accepted by these tools.

    if set(arguments) != {"order_id"}:

        raise ValueError(
            "Invalid tool arguments"
        )

    params = get_server_params(customer_id)

    async with Client(
        stdio_client(params)
    ) as client:

        result = await client.call_tool(
            tool_name,
            arguments
        )

        if result.is_error:

            raise RuntimeError(
                "Private MCP execution failed"
            )

        text = "".join(
            block.text
            for block in result.content
            if block.type == "text"
        )

        data = json.loads(text)

        if not isinstance(data, dict):

            raise ValueError(
                "Invalid tool response"
            )

        return data