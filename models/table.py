from config.database import Database


class CafeTable:
    def __init__(self):
        self.database = Database()

    def get_all(self):
        query = """
            SELECT id, table_number, capacity, status
            FROM tables
            ORDER BY id DESC
        """
        return self.database.fetch_all(query)

    def find_by_number(self, table_number):
        query = """
            SELECT id, table_number
            FROM tables
            WHERE table_number = ?
            LIMIT 1
        """
        return self.database.fetch_one(query, (table_number,))

    def find_by_number_except_id(self, table_number, table_id):
        query = """
            SELECT id, table_number
            FROM tables
            WHERE table_number = ?
            AND id != ?
            LIMIT 1
        """
        return self.database.fetch_one(query, (table_number, table_id))

    def create(self, table_number, capacity, status):
        query = """
            INSERT INTO tables (table_number, capacity, status)
            VALUES (?, ?, ?)
        """
        return self.database.execute_query(
            query,
            (table_number, capacity, status)
        )

    def update(self, table_id, table_number, capacity, status):
        query = """
            UPDATE tables
            SET table_number = ?,
                capacity = ?,
                status = ?
            WHERE id = ?
        """
        return self.database.execute_query(
            query,
            (table_number, capacity, status, table_id)
        )

    def delete(self, table_id):
        query = "DELETE FROM tables WHERE id = ?"
        return self.database.execute_query(query, (table_id,))

    def get_available_tables(self):
        query = """
            SELECT id, table_number, capacity, status
            FROM tables
            WHERE status = 'available'
            ORDER BY table_number ASC
        """
        return self.database.fetch_all(query)