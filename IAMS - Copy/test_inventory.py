# test_inventory.py
from core.inventory_logic import InventoryLogic
from database.db_manager import DatabaseManager
import os

def cleanup_database():
    """Helper function to delete the database file for a clean test."""
    if os.path.exists("inventory_accounting.db"):
        os.remove("inventory_accounting.db")

def test_inventory_logic():
    print("--- Starting Inventory Logic Test ---")

    # Ensure a clean slate
    cleanup_database()

    # Initialize the database
    db_manager = DatabaseManager()
    db_manager.initialize_database()

    logic = InventoryLogic()

    # Test 1: Add a new item
    print("Test 1: Adding a new item...")
    success = logic.add_item("Laptop", "LAP101", "Powerful laptop for professionals", "Electronics", 50, 1000.00, 1500.00)
    assert success is True, "Failed to add item."
    print("  - Item added successfully.")

    # Test 2: Get all items
    print("Test 2: Retrieving all items...")
    items = logic.get_all_items()
    assert len(items) == 1, "Incorrect number of items returned."
    print(f"  - Found {len(items)} item(s).")
    print(f"  - Item details: {items[0]}")

    item_id = items[0][0] # Get the ID of the first item

    # Test 3: Update item stock
    print("Test 3: Updating item stock...")
    success = logic.update_item_stock(item_id, 10)
    assert success is True, "Failed to update stock."

    updated_items = logic.get_all_items()
    updated_stock = updated_items[0][5] # The 6th column is stock_quantity
    assert updated_stock == 60, "Stock quantity was not updated correctly."
    print("  - Stock updated successfully. New quantity is 60.")

    print("--- Inventory Logic Test Passed! ---")

if __name__ == "__main__":
    test_inventory_logic()
