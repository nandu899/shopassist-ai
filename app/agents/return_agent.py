from app.private_mcp_client import (
    call_private_mcp_tool
)


async def return_agent(
    order_id: str | None,
    customer_id: str | None
):

    if not customer_id:

        return {
            "answer": "Please sign in to request a return."
        }

    if not order_id:

        return {
            "answer": "Please provide your order number."
        }

    try:

        result = await call_private_mcp_tool(
            "check_return",
            {"order_id": order_id},
            customer_id
        )

    except Exception:

        return {
            "answer": "Return eligibility could not be verified."
        }

    if not result.get("found"):

        return {
            "answer": "I could not access that order."
        }

    if result.get("eligible"):

        return {

            "answer": (
                f'Your {result["product_name"]} '
                f'is within the '
                f'{result["return_window"]}-day '
                f'return window. '
                f'{result["condition_requirement"]}. '
                f'Please confirm your return request.'
            ),

            "return_offer": {
                "order_id": order_id,
                "product_name": result["product_name"],
                "condition_requirement":
                    result["condition_requirement"]
            }
        }

    reason = result.get("reason")

    if reason == "RETURN_WINDOW_EXPIRED":

        return {
            "answer": (
                "The return period has expired. "
                "Please contact support for exceptions."
            )
        }

    if reason == "ALREADY_REQUESTED":

        return {
            "answer": (
                "A return request already exists. "
                f'Reference: {result["return_id"]}'
            )
        }

    if reason == "REFUND_ALREADY_REQUESTED":

        return {
            "answer": (
                "A refund has already been requested "
                "for this order."
            )
        }

    return {
        "answer": (
            "This order is not currently eligible "
            "for an automated return. "
            "Please contact support."
        )
    }