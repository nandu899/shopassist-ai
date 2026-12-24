from app.agents.intent_classifier import classify_intent
from app.models.intent import Intent, ClassificationResult


async def route_classification(
    message: str,
    result: ClassificationResult
):

    if result.intent == Intent.HUMAN_ESCALATION:
        answer = "Human support integration is coming soon."

    elif result.intent == Intent.PRODUCT_AVAILABILITY:
        answer = "Inventory integration is coming soon."

    elif result.intent == Intent.RETURN_POLICY:
        answer = "Policy search is coming soon."

    elif result.intent == Intent.RETURN_REQUEST:
        answer = "Return processing is coming soon."

    elif result.intent == Intent.REFUND_STATUS:
        answer = "Refund lookup is coming soon."

    else:
        answer = "Could you clarify your support request?"

    return {
        "intent": result.intent.value,
        "answer": answer
    }


async def handle_message(message: str):

    result = await classify_intent(message)

    return await route_classification(
        message,
        result
    )