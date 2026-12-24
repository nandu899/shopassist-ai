from enum import Enum
from pydantic import BaseModel


class Intent(str, Enum):
    PRODUCT_AVAILABILITY = "PRODUCT_AVAILABILITY"
    RETURN_POLICY = "RETURN_POLICY"
    RETURN_REQUEST = "RETURN_REQUEST"
    REFUND_STATUS = "REFUND_STATUS"
    HUMAN_ESCALATION = "HUMAN_ESCALATION"
    UNKNOWN = "UNKNOWN"


class ClassificationResult(BaseModel):
    intent: Intent
    product_name: str | None = None
    order_id: str | None = None
    requires_clarification: bool
