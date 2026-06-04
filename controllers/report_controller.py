import csv
from config.database import Database
from models.menu import Menu


class ReportController:
    def __init__(self):
        self.database = Database()
        self.menu_model = Menu()

    def get_low_stock_alert(self):
        return self.menu_model.get_low_stock_menus()

    def get_transaction_history(
        self,
        start_date="",
        end_date="",
        payment_method="All",
        category_id="All",
        cashier_name=""
    ):
        query = """
            SELECT 
                transactions.id,
                transactions.transaction_date,
                orders.id AS order_id,
                users.full_name AS cashier_name,
                tables.table_number,
                transactions.payment_method,
                orders.total_price,
                transactions.paid_amount,
                transactions.change_amount
            FROM transactions
            JOIN orders ON transactions.order_id = orders.id
            JOIN users ON orders.user_id = users.id
            JOIN tables ON orders.table_id = tables.id
            WHERE 1 = 1
        """

        params = []

        if start_date:
            query += " AND DATE(transactions.transaction_date) >= ?"
            params.append(start_date)

        if end_date:
            query += " AND DATE(transactions.transaction_date) <= ?"
            params.append(end_date)

        if payment_method != "All":
            query += " AND transactions.payment_method = ?"
            params.append(payment_method)

        if category_id != "All":
            query += """
                AND orders.id IN (
                    SELECT order_items.order_id
                    FROM order_items
                    JOIN menus ON order_items.menu_id = menus.id
                    WHERE menus.category_id = ?
                )
            """
            params.append(category_id)

        if cashier_name.strip():
            query += " AND users.full_name LIKE ?"
            params.append(f"%{cashier_name.strip()}%")

        query += " ORDER BY transactions.transaction_date DESC"

        return self.database.fetch_all(query, tuple(params))

    def get_categories(self):
        query = """
            SELECT id, category_name
            FROM categories
            ORDER BY category_name ASC
        """
        return self.database.fetch_all(query)

    def get_daily_sales_report(self):
        query = """
            SELECT 
                DATE(transaction_date) AS sales_date,
                COUNT(*) AS total_transactions,
                SUM(orders.total_price) AS total_sales
            FROM transactions
            JOIN orders ON transactions.order_id = orders.id
            GROUP BY DATE(transaction_date)
            ORDER BY sales_date DESC
        """
        return self.database.fetch_all(query)

    def get_monthly_sales_report(self):
        query = """
            SELECT 
                strftime('%Y-%m', transaction_date) AS sales_month,
                COUNT(*) AS total_transactions,
                SUM(orders.total_price) AS total_sales
            FROM transactions
            JOIN orders ON transactions.order_id = orders.id
            GROUP BY strftime('%Y-%m', transaction_date)
            ORDER BY sales_month DESC
        """
        return self.database.fetch_all(query)

    def get_best_selling_menu_report(self):
        query = """
            SELECT 
                menus.name,
                categories.category_name,
                SUM(order_items.quantity) AS total_sold,
                SUM(order_items.subtotal) AS total_sales
            FROM order_items
            JOIN menus ON order_items.menu_id = menus.id
            JOIN categories ON menus.category_id = categories.id
            JOIN orders ON order_items.order_id = orders.id
            WHERE orders.order_status = 'paid'
            GROUP BY menus.id, menus.name, categories.category_name
            ORDER BY total_sold DESC
        """
        return self.database.fetch_all(query)

    def export_to_csv(self, file_path, rows):
        if not rows:
            return False, "Tidak ada data untuk diekspor."

        try:
            with open(file_path, "w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)

            return True, "Laporan berhasil diekspor."

        except Exception as error:
            return False, f"Gagal mengekspor laporan: {error}"

    def get_dashboard_summary(self):
        query = """
            SELECT
                COALESCE(SUM(orders.total_price), 0) AS total_sales_today,
                COUNT(transactions.id) AS total_transactions_today
            FROM transactions
            JOIN orders ON transactions.order_id = orders.id
            WHERE DATE(transactions.transaction_date) = DATE('now', 'localtime')
        """
        sales = self.database.fetch_one(query)

        table_query = """
            SELECT
                SUM(CASE WHEN status = 'occupied' THEN 1 ELSE 0 END) AS occupied_tables,
                SUM(CASE WHEN status = 'available' THEN 1 ELSE 0 END) AS available_tables
            FROM tables
        """
        tables = self.database.fetch_one(table_query)

        best_menu_query = """
            SELECT menus.name
            FROM order_items
            JOIN menus ON order_items.menu_id = menus.id
            JOIN orders ON order_items.order_id = orders.id
            WHERE orders.order_status = 'paid'
            GROUP BY menus.id, menus.name
            ORDER BY SUM(order_items.quantity) DESC
            LIMIT 1
        """
        best_menu = self.database.fetch_one(best_menu_query)

        return {
            "total_sales_today": sales["total_sales_today"] if sales else 0,
            "total_transactions_today": sales["total_transactions_today"] if sales else 0,
            "occupied_tables": tables["occupied_tables"] if tables and tables["occupied_tables"] else 0,
            "available_tables": tables["available_tables"] if tables and tables["available_tables"] else 0,
            "best_selling_menu": best_menu["name"] if best_menu else "Tidak ada data"
        }

    def get_sales_chart_data(self):
        query = """
            SELECT 
                DATE(transactions.transaction_date) AS sales_date,
                SUM(orders.total_price) AS total_sales,
                COUNT(transactions.id) AS total_transactions
            FROM transactions
            JOIN orders ON transactions.order_id = orders.id
            GROUP BY DATE(transactions.transaction_date)
            ORDER BY sales_date ASC
            LIMIT 7
        """
        return self.database.fetch_all(query)

    def get_transaction_detail(self, transaction_id):
        query = """
            SELECT 
                transactions.id AS transaction_id,
                transactions.transaction_date,
                transactions.payment_method,
                transactions.paid_amount,
                transactions.change_amount,
                orders.id AS order_id,
                orders.total_price,
                tables.table_number,
                users.full_name AS cashier_name
            FROM transactions
            JOIN orders ON transactions.order_id = orders.id
            JOIN tables ON orders.table_id = tables.id
            JOIN users ON orders.user_id = users.id
            WHERE transactions.id = ?
            LIMIT 1
        """
        return self.database.fetch_one(query, (transaction_id,))

    def get_transaction_items(self, transaction_id):
        query = """
            SELECT 
                menus.name,
                order_items.quantity,
                order_items.subtotal
            FROM transactions
            JOIN orders ON transactions.order_id = orders.id
            JOIN order_items ON orders.id = order_items.order_id
            JOIN menus ON order_items.menu_id = menus.id
            WHERE transactions.id = ?
        """
        return self.database.fetch_all(query, (transaction_id,))