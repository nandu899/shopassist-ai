import os

from typing import Literal

from dotenv import load_dotenv

from fastapi import (
    FastAPI,
    Depends,
    HTTPException
)

from pydantic import BaseModel, Field

from app.orchestrator import handle_message

from app.services.return_service import (
    create_return_request
)

load_dotenv()

app = FastAPI(title="ShopAssist AI")


class ChatRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=2000
    )


class ReturnConfirmation(BaseModel):

    order_id: str = Field(
        pattern=r"^ORD-\d{4}$"
    )

    reason: Literal[
        "DAMAGED",
        "WRONG_PRODUCT",
        "CHANGED_MIND"
    ]

    confirmed: bool

    condition_confirmed: bool


def get_current_customer():

    if os.getenv("APP_ENV") == "local":

        return os.getenv(
            "SHOPASSIST_DEMO_CUSTOMER_ID"
        )

    return None


@app.get("/health")
def health():

    return {"status": "UP"}


@app.post("/chat")
async def chat(
    request: ChatRequest,
    customer_id: str | None = Depends(
        get_current_customer
    )
):

    return await handle_message(
        request.message,
        customer_id
    )


@app.post("/returns/confirm")
def confirm_return(
    request: ReturnConfirmation,
    customer_id: str | None = Depends(
        get_current_customer
    )
):

    if not customer_id:

        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    if not request.confirmed:

        raise HTTPException(
            status_code=400,
            detail="Customer confirmation required"
        )

    if not request.condition_confirmed:

        raise HTTPException(
            status_code=400,
            detail="Return conditions must be confirmed"
        )

    result = create_return_request(
        order_id=request.order_id,
        customer_id=customer_id,
        reason=request.reason,
        condition_confirmed=request.condition_confirmed
    )

    if result.get("return_id"):

        return result

    if result.get("reason") == "ORDER_UNAVAILABLE":

        raise HTTPException(
            status_code=404,
            detail="Order unavailable"
        )

    raise HTTPException(
        status_code=409,
        detail=result.get(
            "reason",
            "RETURN_NOT_ALLOWED"
        )
    )