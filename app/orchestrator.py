from app.models.intent import (
    Intent,
    ClassificationResult
)

from app.agents.intent_classifier import classify_intent

from app.agents.shopping_agent import shopping_agent

from app.agents.policy_agent import policy_agent

from app.agents.refund_agent import refund_agent

from app.agents.return_agent import return_agent


async def route_classification(
    message: str,
    result: ClassificationResult,
    customer_id: str | None = None
):

    if result.intent == Intent.REFUND_STATUS:

        answer = await refund_agent(
            result.order_id,
            customer_id
        )

    elif result.intent == Intent.RETURN_REQUEST:

        response = await return_agent(
            result.order_id,
            customer_id
        )

        return {
            "intent": result.intent.value,
            **response
        }

    elif result.intent == Intent.PRODUCT_AVAILABILITY:

        answer = await shopping_agent(
            result.product_name
        )

    elif result.intent == Intent.RETURN_POLICY:

        answer = await policy_agent(message)

    elif result.intent == Intent.HUMAN_ESCALATION:

        answer = (
            "Human support integration will be "
            "available in Phase 8."
        )

    else:

        answer = "Could you clarify your request?"

    return {
        "intent": result.intent.value,
        "answer": answer
    }


async def handle_message(
    message: str,
    customer_id: str | None = None
):

    classification = await classify_intent(
        message
    )

    return await route_classification(
        message,
        classification,
        customer_id
    )