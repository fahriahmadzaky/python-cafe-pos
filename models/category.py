from config.database import Database


class Category:
    def __init__(self):
        self.database = Database()

    def get_all(self):
        query = """
            SELECT 
                categories.id,
                categories.category_name,
                categories.description,
                categories.created_at,
                COUNT(menus.id) AS total_menus
            FROM categories
            LEFT JOIN menus ON categories.id = menus.category_id
            GROUP BY categories.id
            ORDER BY categories.id DESC
        """
        return self.database.fetch_all(query)

    def search(self, keyword):
        query = """
            SELECT 
                categories.id,
                categories.category_name,
                categories.description,
                categories.created_at,
                COUNT(menus.id) AS total_menus
            FROM categories
            LEFT JOIN menus ON categories.id = menus.category_id
            WHERE categories.category_name LIKE ?
               OR categories.description LIKE ?
            GROUP BY categories.id
            ORDER BY categories.id DESC
        """
        search_keyword = f"%{keyword}%"
        return self.database.fetch_all(query, (search_keyword, search_keyword))

    def find_by_name(self, category_name):
        query = """
            SELECT id, category_name
            FROM categories
            WHERE category_name = ?
            LIMIT 1
        """
        return self.database.fetch_one(query, (category_name,))

    def find_by_name_except_id(self, category_name, category_id):
        query = """
            SELECT id, category_name
            FROM categories
            WHERE category_name = ?
            AND id != ?
            LIMIT 1
        """
        return self.database.fetch_one(query, (category_name, category_id))

    def create(self, category_name, description):
        query = """
            INSERT INTO categories (category_name, description)
            VALUES (?, ?)
        """
        return self.database.execute_query(query, (category_name, description))

    def update(self, category_id, category_name, description):
        query = """
            UPDATE categories
            SET category_name = ?,
                description = ?
            WHERE id = ?
        """
        return self.database.execute_query(query, (category_name, description, category_id))

    def delete(self, category_id):
        query = """
            DELETE FROM categories
            WHERE id = ?
        """
        return self.database.execute_query(query, (category_id,))

    def is_used_by_menu(self, category_id):
        query = """
            SELECT COUNT(*) AS total
            FROM menus
            WHERE category_id = ?
        """
        result = self.database.fetch_one(query, (category_id,))
        return result["total"] > 0