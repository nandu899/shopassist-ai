from datetime import date, timedelta

from app.database.connection import get_connection


def initialize_db():

    today = date.today()

    with get_connection() as db:

        db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                product_name TEXT NOT NULL,
                refund_amount INTEGER,
                refund_status TEXT NOT NULL
            )
        """)

        columns = {
            row["name"]
            for row in db.execute(
                "PRAGMA table_info(orders)"
            )
        }

        new_columns = {
            "delivery_date": "TEXT",
            "delivery_status": "TEXT",
            "category": "TEXT"
        }

        for name, data_type in new_columns.items():

            if name not in columns:

                db.execute(
                    f"ALTER TABLE orders "
                    f"ADD COLUMN {name} {data_type}"
                )

        demo_orders = [
            (
                "ORD-1001", "CUST-001",
                "Sony Headphones", 7999,
                "PROCESSING", 5
            ),
            (
                "ORD-1002", "CUST-001",
                "Samsung Galaxy A55", None,
                "NOT_REQUESTED", 3
            ),
            (
                "ORD-1003", "CUST-002",
                "Apple iPhone 16", 69999,
                "COMPLETED", 10
            ),
            (
                "ORD-1004", "CUST-001",
                "Bluetooth Speaker", None,
                "NOT_REQUESTED", 20
            )
        ]

        for order in demo_orders:

            order_id, customer_id, product, amount, status, days = order

            delivery_date = (
                today - timedelta(days=days)
            ).isoformat()

            db.execute("""
                INSERT OR IGNORE INTO orders (
                    order_id,
                    customer_id,
                    product_name,
                    refund_amount,
                    refund_status
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                order_id,
                customer_id,
                product,
                amount,
                status
            ))

            db.execute("""
                UPDATE orders
                SET
                    delivery_date = COALESCE(
                        delivery_date, ?
                    ),
                    delivery_status = COALESCE(
                        delivery_status, 'DELIVERED'
                    ),
                    category = COALESCE(
                        category, 'ELECTRONICS'
                    )
                WHERE order_id = ?
                AND customer_id = ?
            """, (
                delivery_date,
                order_id,
                customer_id
            ))

        db.execute("""
            CREATE TABLE IF NOT EXISTS return_requests (
                return_id TEXT PRIMARY KEY,
                order_id TEXT NOT NULL UNIQUE,
                reason TEXT NOT NULL,
                status TEXT NOT NULL,
                policy_version TEXT NOT NULL,
                condition_confirmed INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(order_id)
                    REFERENCES orders(order_id)
            )
        """)


if __name__ == "__main__":

    initialize_db()

    print("ShopAssist database initialized.")