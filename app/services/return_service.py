from datetime import date, datetime, timezone
from uuid import uuid4

from app.database.connection import get_connection


RETURN_POLICIES = {

    "ELECTRONICS": {
        "return_days": 7,
        "version": "RET-001 v1.0",
        "condition": "Original packaging and accessories required"
    },

    "CLOTHING": {
        "return_days": 30,
        "version": "RET-002 v1.0",
        "condition": "Unused product with original tags"
    }
}


RETURN_REASONS = {
    "DAMAGED",
    "WRONG_PRODUCT",
    "CHANGED_MIND"
}


def _check_eligibility(db, order_id, customer_id):

    order = db.execute("""
        SELECT *
        FROM orders
        WHERE order_id = ?
        AND customer_id = ?
    """, (
        order_id,
        customer_id
    )).fetchone()

    if order is None:

        return {
            "found": False,
            "eligible": False,
            "reason": "ORDER_UNAVAILABLE"
        }

    existing = db.execute("""
        SELECT return_id, status
        FROM return_requests
        WHERE order_id = ?
    """, (order_id,)).fetchone()

    if existing:

        return {
            "found": True,
            "eligible": False,
            "reason": "ALREADY_REQUESTED",
            "return_id": existing["return_id"],
            "status": existing["status"]
        }

    if order["refund_status"] != "NOT_REQUESTED":

        return {
            "found": True,
            "eligible": False,
            "reason": "REFUND_ALREADY_REQUESTED"
        }

    if order["delivery_status"] != "DELIVERED":

        return {
            "found": True,
            "eligible": False,
            "reason": "NOT_DELIVERED"
        }

    policy = RETURN_POLICIES.get(
        order["category"]
    )

    if policy is None:

        return {
            "found": True,
            "eligible": False,
            "reason": "POLICY_UNAVAILABLE"
        }

    try:

        delivered = date.fromisoformat(
            order["delivery_date"]
        )

        days = (date.today() - delivered).days

    except (ValueError, TypeError):

        return {
            "found": True,
            "eligible": False,
            "reason": "INVALID_DELIVERY_DATE"
        }

    if days < 0:

        return {
            "found": True,
            "eligible": False,
            "reason": "INVALID_DELIVERY_DATE"
        }

    if days > policy["return_days"]:

        return {
            "found": True,
            "eligible": False,
            "reason": "RETURN_WINDOW_EXPIRED",
            "days_since_delivery": days,
            "return_window": policy["return_days"]
        }

    return {
        "found": True,
        "eligible": True,
        "order_id": order_id,
        "product_name": order["product_name"],
        "policy_version": policy["version"],
        "condition_requirement": policy["condition"],
        "days_since_delivery": days,
        "return_window": policy["return_days"]
    }


def check_return_eligibility(
    order_id: str,
    customer_id: str
):

    with get_connection() as db:

        return _check_eligibility(
            db,
            order_id,
            customer_id
        )


def create_return_request(
    order_id: str,
    customer_id: str,
    reason: str,
    condition_confirmed: bool
):

    if reason not in RETURN_REASONS:

        return {
            "created": False,
            "reason": "INVALID_RETURN_REASON"
        }

    if not condition_confirmed:

        return {
            "created": False,
            "reason": "CONDITION_NOT_CONFIRMED"
        }

    with get_connection() as db:

        # Lock the write transaction before checking
        # eligibility to avoid duplicate requests.

        db.execute("BEGIN IMMEDIATE")

        eligibility = _check_eligibility(
            db,
            order_id,
            customer_id
        )

        if eligibility.get("reason") == "ALREADY_REQUESTED":

            return {
                "created": False,
                "return_id": eligibility["return_id"],
                "status": eligibility["status"],
                "reason": "ALREADY_REQUESTED"
            }

        if not eligibility["eligible"]:

            return {
                "created": False,
                "reason": eligibility["reason"]
            }

        return_id = f"RET-{uuid4().hex[:12].upper()}"

        db.execute("""
            INSERT INTO return_requests (
                return_id,
                order_id,
                reason,
                status,
                policy_version,
                condition_confirmed,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            return_id,
            order_id,
            reason,
            "REQUESTED",
            eligibility["policy_version"],
            1,
            datetime.now(timezone.utc).isoformat()
        ))

        return {
            "created": True,
            "return_id": return_id,
            "order_id": order_id,
            "status": "REQUESTED"
        }