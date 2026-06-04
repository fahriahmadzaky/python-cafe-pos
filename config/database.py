import os
import sqlite3


class Database:
    def __init__(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.database_path = os.path.join(base_dir, "database", "cafe_pos_db.db")

    def get_connection(self):
        try:
            os.makedirs(os.path.dirname(self.database_path), exist_ok=True)
            connection = sqlite3.connect(self.database_path)
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys = ON")
            return connection

        except sqlite3.Error as error:
            print(f"Database connection error: {error}")
            return None

    def fetch_one(self, query, params=None):
        connection = self.get_connection()

        if connection is None:
            return None

        cursor = None

        try:
            cursor = connection.cursor()
            cursor.execute(query, params or ())
            row = cursor.fetchone()
            return dict(row) if row else None

        except sqlite3.Error as error:
            print(f"Fetch one error: {error}")
            return None

        finally:
            if cursor:
                cursor.close()
            connection.close()

    def fetch_all(self, query, params=None):
        connection = self.get_connection()

        if connection is None:
            return []

        cursor = None

        try:
            cursor = connection.cursor()
            cursor.execute(query, params or ())
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

        except sqlite3.Error as error:
            print(f"Fetch all error: {error}")
            return []

        finally:
            if cursor:
                cursor.close()
            connection.close()

    def execute_query(self, query, params=None):
        connection = self.get_connection()

        if connection is None:
            return False

        cursor = None

        try:
            cursor = connection.cursor()
            cursor.execute(query, params or ())
            connection.commit()
            return True

        except sqlite3.Error as error:
            print(f"Execute query error: {error}")
            connection.rollback()
            return False

        finally:
            if cursor:
                cursor.close()
            connection.close()
