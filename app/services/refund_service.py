import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def get_refund_status(
    order_id: str,
    authenticated_customer_id: str
):

    with sqlite3.connect(
        ROOT / "shopassist.db"
    ) as db:

        db.row_factory = sqlite3.Row

        row = db.execute("""
            SELECT
                order_id,
                refund_amount,
                refund_status
            FROM orders
            WHERE order_id = ?
            AND customer_id = ?
        """, (
            order_id,
            authenticated_customer_id
        )).fetchone()

        if row is None:

            return {
                "found": False,
                "message": "Order unavailable"
            }

        return {
            "found": True,
            **dict(row)
        }