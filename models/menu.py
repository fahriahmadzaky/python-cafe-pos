from config.database import Database

LOW_STOCK_THRESHOLD = 3


class Menu:
    def __init__(self):
        self.database = Database()

    def get_all(self):
        query = """
            SELECT menus.id, menus.category_id, categories.category_name,
                   menus.name, menus.price, menus.stock,
                   menus.image_path, menus.is_available, menus.created_at
            FROM menus
            JOIN categories ON menus.category_id = categories.id
            ORDER BY menus.id DESC
        """
        return self.database.fetch_all(query)

    def search_by_name(self, keyword):
        query = """
            SELECT menus.id, menus.category_id, categories.category_name,
                   menus.name, menus.price, menus.stock,
                   menus.image_path, menus.is_available, menus.created_at
            FROM menus
            JOIN categories ON menus.category_id = categories.id
            WHERE menus.name LIKE ?
            ORDER BY menus.id DESC
        """
        return self.database.fetch_all(query, (f"%{keyword}%",))

    def filter_by_category(self, category_id):
        query = """
            SELECT menus.id, menus.category_id, categories.category_name,
                   menus.name, menus.price, menus.stock,
                   menus.image_path, menus.is_available, menus.created_at
            FROM menus
            JOIN categories ON menus.category_id = categories.id
            WHERE menus.category_id = ?
            ORDER BY menus.id DESC
        """
        return self.database.fetch_all(query, (category_id,))

    def get_low_stock_menus(self):
        query = """
            SELECT menus.id, menus.name, menus.stock,
                   categories.category_name
            FROM menus
            JOIN categories ON menus.category_id = categories.id
            WHERE menus.stock <= ?
            ORDER BY menus.stock ASC
        """
        return self.database.fetch_all(query, (LOW_STOCK_THRESHOLD,))

    def find_by_name(self, name):
        query = "SELECT id FROM menus WHERE name = ? LIMIT 1"
        return self.database.fetch_one(query, (name,))

    def find_by_name_except_id(self, name, menu_id):
        query = "SELECT id FROM menus WHERE name = ? AND id != ? LIMIT 1"
        return self.database.fetch_one(query, (name, menu_id))

    def create(self, category_id, name, price, stock, image_path, is_available):
        query = """
            INSERT INTO menus
            (category_id, name, price, stock, image_path, is_available)
            VALUES (
                ?, ?, ?, ?, ?,
                CASE WHEN ? <= 0 THEN 0 ELSE ? END
            )
        """
        return self.database.execute_query(
            query,
            (category_id, name, price, stock, image_path, stock, is_available)
        )

    def update(self, menu_id, category_id, name, price, stock, image_path, is_available):
        query = """
            UPDATE menus
            SET category_id = ?,
                name = ?,
                price = ?,
                stock = ?,
                image_path = ?,
                is_available = CASE WHEN ? <= 0 THEN 0 ELSE ? END
            WHERE id = ?
        """
        return self.database.execute_query(
            query,
            (category_id, name, price, stock, image_path, stock, is_available, menu_id)
        )

    def delete(self, menu_id):
        query = "DELETE FROM menus WHERE id = ?"
        return self.database.execute_query(query, (menu_id,))