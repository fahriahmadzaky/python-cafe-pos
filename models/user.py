from config.database import Database


class User:
    def __init__(self):
        self.database = Database()

    def find_by_username(self, username):
        query = """
            SELECT id, username, password, full_name, role
            FROM users
            WHERE username = ?
            LIMIT 1
        """
        return self.database.fetch_one(query, (username,))

    def get_all(self):
        query = """
            SELECT id, username, full_name, role
            FROM users
            ORDER BY id DESC
        """
        return self.database.fetch_all(query)

    def search(self, keyword):
        query = """
            SELECT id, username, full_name, role
            FROM users
            WHERE username LIKE ?
               OR full_name LIKE ?
               OR role LIKE ?
            ORDER BY id DESC
        """
        search_keyword = f"%{keyword}%"
        return self.database.fetch_all(
            query,
            (search_keyword, search_keyword, search_keyword)
        )

    def find_by_username_except_id(self, username, user_id):
        query = """
            SELECT id, username
            FROM users
            WHERE username = ?
            AND id != ?
            LIMIT 1
        """
        return self.database.fetch_one(query, (username, user_id))

    def create(self, username, password, full_name, role):
        query = """
            INSERT INTO users (username, password, full_name, role)
            VALUES (?, ?, ?, ?)
        """
        return self.database.execute_query(
            query,
            (username, password, full_name, role)
        )

    def update(self, user_id, username, full_name, role):
        query = """
            UPDATE users
            SET username = ?,
                full_name = ?,
                role = ?
            WHERE id = ?
        """
        return self.database.execute_query(
            query,
            (username, full_name, role, user_id)
        )

    def update_password(self, user_id, password):
        query = """
            UPDATE users
            SET password = ?
            WHERE id = ?
        """
        return self.database.execute_query(query, (password, user_id))

    def delete(self, user_id):
        query = """
            DELETE FROM users
            WHERE id = ?
        """
        return self.database.execute_query(query, (user_id,))