import os
import json

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mcp.server import MCPServer

from app.services.order_service import (
    get_order_details
)

from app.services.refund_service import (
    get_refund_status
)

from app.services.return_service import (
    check_return_eligibility
)

mcp = MCPServer("ShopAssist Private")


def customer_identity():

    customer_id = os.getenv(
        "SHOPASSIST_CUSTOMER_ID"
    )

    if not customer_id:

        raise PermissionError(
            "Authentication required"
        )

    return customer_id


@mcp.tool()
def check_refund(order_id: str) -> str:
    """
    Retrieve the refund status of an order
    belonging to the authenticated customer.
    """

    result = get_refund_status(
        order_id,
        customer_identity()
    )

    return json.dumps(result)


@mcp.tool()
def get_order(order_id: str) -> str:
    """
    Retrieve order details for the
    authenticated customer.
    """

    result = get_order_details(
        order_id,
        customer_identity()
    )

    return json.dumps(result)


@mcp.tool()
def check_return(order_id: str) -> str:
    """
    Verify whether a customer order is
    potentially eligible for a return.
    """

    result = check_return_eligibility(
        order_id,
        customer_identity()
    )

    return json.dumps(result)


if __name__ == "__main__":

    mcp.run(transport="stdio")