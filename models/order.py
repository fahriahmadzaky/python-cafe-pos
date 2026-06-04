from config.database import Database


class Order:
    def __init__(self):
        self.database = Database()

    def get_available_tables(self):
        query = """
            SELECT id, table_number
            FROM tables
            WHERE status = 'available'
            ORDER BY table_number ASC
        """
        return self.database.fetch_all(query)

    def get_menus_grouped(self):
        query = """
            SELECT 
                menus.id,
                menus.name,
                menus.price,
                menus.stock,
                menus.image_path,
                categories.category_name
            FROM menus
            JOIN categories ON menus.category_id = categories.id
            WHERE menus.is_available = 1
            ORDER BY categories.category_name, menus.name
        """
        return self.database.fetch_all(query)

    def get_pending_orders(self):
        query = """
            SELECT orders.id, tables.table_number, users.full_name,
                   orders.total_price, orders.created_at
            FROM orders
            JOIN tables ON orders.table_id = tables.id
            JOIN users ON orders.user_id = users.id
            WHERE orders.order_status = 'pending'
            ORDER BY orders.id DESC
        """
        return self.database.fetch_all(query)

    def get_order_items(self, order_id):
        query = """
            SELECT menus.name, order_items.quantity, order_items.subtotal
            FROM order_items
            JOIN menus ON order_items.menu_id = menus.id
            WHERE order_items.order_id = ?
        """
        return self.database.fetch_all(query, (order_id,))

    def save_order(self, table_id, user_id, total_price, cart_items):
        connection = self.database.get_connection()

        if connection is None:
            return False

        cursor = None

        try:
            cursor = connection.cursor()

            order_query = """
                INSERT INTO orders (table_id, user_id, order_status, total_price)
                VALUES (?, ?, 'pending', ?)
            """
            cursor.execute(order_query, (table_id, user_id, total_price))

            order_id = cursor.lastrowid

            item_query = """
                INSERT INTO order_items (order_id, menu_id, quantity, subtotal)
                VALUES (?, ?, ?, ?)
            """

            for item in cart_items:
                cursor.execute(
                    item_query,
                    (
                        order_id,
                        item["menu_id"],
                        item["quantity"],
                        item["subtotal"]
                    )
                )

            table_query = """
                UPDATE tables
                SET status = 'occupied'
                WHERE id = ?
            """
            cursor.execute(table_query, (table_id,))

            connection.commit()
            return True

        except Exception as error:
            print(f"Save order error: {error}")
            connection.rollback()
            return False

        finally:
            if cursor:
                cursor.close()
            connection.close()