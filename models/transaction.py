from config.database import Database


class Transaction:
    def __init__(self):
        self.database = Database()

    def get_order_for_payment(self, order_id):
        query = """
            SELECT orders.id, orders.table_id, tables.table_number,
                   orders.total_price, orders.order_status
            FROM orders
            JOIN tables ON orders.table_id = tables.id
            WHERE orders.id = ?
            LIMIT 1
        """
        return self.database.fetch_one(query, (order_id,))

    def get_order_items_for_stock(self, order_id):
        query = """
            SELECT order_items.menu_id, order_items.quantity, menus.stock
            FROM order_items
            JOIN menus ON order_items.menu_id = menus.id
            WHERE order_items.order_id = ?
        """
        return self.database.fetch_all(query, (order_id,))

    def save_payment(self, order_id, table_id, payment_method, paid_amount, change_amount):
        connection = self.database.get_connection()

        if connection is None:
            return False

        cursor = None

        try:
            cursor = connection.cursor()

            transaction_query = """
                INSERT INTO transactions
                (order_id, payment_method, paid_amount, change_amount, transaction_date)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            """
            cursor.execute(
                transaction_query,
                (order_id, payment_method, paid_amount, change_amount)
            )

            update_order_query = """
                UPDATE orders
                SET order_status = 'paid'
                WHERE id = ?
            """
            cursor.execute(update_order_query, (order_id,))

            items_query = """
                SELECT menu_id, quantity
                FROM order_items
                WHERE order_id = ?
            """
            cursor.execute(items_query, (order_id,))
            items = cursor.fetchall()

            for item in items:
                update_stock_query = """
                    UPDATE menus
                    SET 
                        stock = stock - ?,
                        is_available = CASE
                            WHEN stock - ? <= 0 THEN 0
                            ELSE is_available
                        END
                    WHERE id = ?
                """
                cursor.execute(
                    update_stock_query,
                    (
                        item["quantity"],
                        item["quantity"],
                        item["menu_id"]
                    )
                )

            # Tidak update table ke available karena pembayaran dilakukan di awal.
            # Meja tetap occupied sampai nanti ada fitur clear table.

            connection.commit()
            return True

        except Exception as error:
            print(f"Save payment error: {error}")
            connection.rollback()
            return False

        finally:
            if cursor:
                cursor.close()
            connection.close()