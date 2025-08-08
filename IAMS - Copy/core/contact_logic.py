from database.db_manager import DatabaseManager

class ContactLogic:
    def __init__(self):
        self.db_manager = DatabaseManager()

    def get_vendors(self):
        with self.db_manager.transaction() as (cursor, conn):
            cursor.execute("SELECT id, name FROM contacts WHERE type = 'VENDOR'")
            return cursor.fetchall()