# core/inventory_logic.py
from database.db_manager import DatabaseManager
from database.queries import ADD_ITEM, GET_ALL_ITEMS, UPDATE_ITEM_STOCK

class InventoryLogic:
    """
    Handles all business logic related to inventory management.
    """
    def __init__(self):
        self.db_manager = DatabaseManager()

    def add_item(self, name, sku, description, category, stock, cost, selling):
        """Adds a new item to the database."""
        success, error_or_id = self.db_manager.execute_query(
            ADD_ITEM, 
            (name, sku, description, category, stock, cost, selling)
        )
        if not success:
            print(f"Error adding item: {error_or_id}")
        return success

    def get_all_items(self):
        """Fetches all items from the database."""
        return self.db_manager.fetch_all(GET_ALL_ITEMS)

    def update_item_stock(self, item_id, quantity_change):
        """Updates the stock quantity for a given item."""
        success, _ = self.db_manager.execute_query(
            UPDATE_ITEM_STOCK, 
            (quantity_change, item_id)
        )
        return success

    def get_item_cost_price(self, item_id):
        """Fetches the cost price of a specific item."""
        query = "SELECT cost_price FROM items WHERE id = ?"
        result = self.db_manager.fetch_one(query, (item_id,))
        return result[0] if result else None
