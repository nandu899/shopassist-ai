from app.private_mcp_client import (
    call_private_mcp_tool
)


async def refund_agent(
    order_id: str | None,
    customer_id: str | None
):

    if not customer_id:

        return "Please sign in to check your refund."

    if not order_id:

        return "Please provide your order number."

    try:

        result = await call_private_mcp_tool(

            "check_refund",

            {"order_id": order_id},

            customer_id
        )

    except Exception:

        return "The refund service is currently unavailable."

    if not result["found"]:

        return "I could not access that order."

    if result.get("order_id") != order_id:

        return "The order could not be verified."

    status = result.get("refund_status")

    amount = result.get("refund_amount")

    if status == "NOT_REQUESTED":

        return "No refund has been requested for this order."

    if not isinstance(amount, int) or amount < 0:

        return "The refund amount could not be verified."

    elif status == "PROCESSING":

        return (
            f"Your refund of ₹{amount:,} "
            f"for order {order_id} is processing."
        )

    elif status == "COMPLETED":

        return (
            f"Your refund of ₹{amount:,} "
            f"for order {order_id} has been completed."
        )

    elif status == "FAILED":

        return (
            "Your refund has failed. "
            "Please contact payment support."
        )

    return "The refund status could not be verified."