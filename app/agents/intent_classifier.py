import os

from dotenv import load_dotenv
from anthropic import AsyncAnthropic, AnthropicError
from pydantic import ValidationError

from app.models.intent import (
    Intent,
    ClassificationResult
)

load_dotenv()

CLASSIFICATION_PROMPT = """
You are the intent classifier for ShopAssist AI.

Classify customer requests into one of these intents:

PRODUCT_AVAILABILITY:
Questions about stock, products or prices.

RETURN_POLICY:
Questions about general return conditions.

RETURN_REQUEST:
Requests to return a purchased product.

REFUND_STATUS:
Questions about refund progress or payments.

HUMAN_ESCALATION:
Requests to speak with a human or manager.

UNKNOWN:
Unclear or unsupported questions.

Extract the product name and order ID when provided.
Do not invent missing values.
Mark ambiguous requests as requiring clarification.
Do not execute any business operations.
"""


async def classify_intent(
    message: str
) -> ClassificationResult:

    try:
        async with AsyncAnthropic(
            api_key=os.environ["ANTHROPIC_API_KEY"]
        ) as client:

            response = await client.messages.parse(
                model=os.environ["ANTHROPIC_MODEL"],
                max_tokens=512,
                system=CLASSIFICATION_PROMPT,
                messages=[
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                output_format=ClassificationResult
            )

            if response.parsed_output is not None:
                return response.parsed_output

    except (AnthropicError, ValidationError):
        pass

    return ClassificationResult(
        intent=Intent.UNKNOWN,
        requires_clarification=True
    )