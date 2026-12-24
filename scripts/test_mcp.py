import asyncio

from app.mcp_client import (
    discover_tools,
    call_mcp_tool
)


async def main():

    tools = await discover_tools()

    print("Available MCP Tools:")

    for tool in tools:
        print(tool["name"])

    result = await call_mcp_tool(
        "check_inventory",
        {
            "product_name": "Samsung Galaxy A55"
        }
    )

    print("Inventory Result:", result)


if __name__ == "__main__":
    asyncio.run(main())