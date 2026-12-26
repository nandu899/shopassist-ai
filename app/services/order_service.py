from app.database.connection import get_connection


def get_order_details(
    order_id: str,
    customer_id: str
):

    with get_connection() as db:

        order = db.execute("""
            SELECT
                order_id,
                product_name,
                delivery_date,
                delivery_status,
                category
            FROM orders
            WHERE order_id = ?
            AND customer_id = ?
        """, (
            order_id,
            customer_id
        )).fetchone()

        if order is None:

            return {"found": False}

        return {
            "found": True,
            **dict(order)
        }