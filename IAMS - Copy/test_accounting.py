# test_accounting.py
from core.accounting_logic import AccountingLogic
from core.inventory_logic import InventoryLogic
from database.db_manager import DatabaseManager
import os

def cleanup_database():
    """Helper function to delete the database file for a clean test."""
    if os.path.exists("inventory_accounting.db"):
        os.remove("inventory_accounting.db")

def test_accounting_logic():
    print("--- Starting Accounting Logic Test ---")

    cleanup_database()
    db_manager = DatabaseManager()
    db_manager.initialize_database()

    acc_logic = AccountingLogic()
    inv_logic = InventoryLogic()

    # Setup: Add a contact and an item first
    print("Setup: Creating a test customer and an item...")
    db_manager.execute_query("INSERT INTO contacts (name, contact_type) VALUES (?, ?)", ("John Doe", "CUSTOMER"))
    customer_id = db_manager.fetch_one("SELECT id FROM contacts WHERE name = 'John Doe'")[0]

    inv_logic.add_item("Monitor", "MON202", "High-resolution monitor", "Electronics", 20, 250.00, 400.00)
    item_id = inv_logic.get_all_items()[0][0]

    # Test 1: Record a new sale
    print("Test 1: Recording a sale...")
    items_sold = [(item_id, 2, 400.00)] # Selling 2 monitors at $400 each
    success = acc_logic.record_sale(customer_id, items_sold)
    assert success is True, "Failed to record sale."
    print("  - Sale recorded successfully.")

    # Test 2: Check if inventory was updated
    print("Test 2: Checking inventory stock...")
    updated_items = inv_logic.get_all_items()
    updated_stock = updated_items[0][5]
    assert updated_stock == 18, "Inventory stock was not updated correctly."
    print("  - Inventory stock updated correctly. New quantity is 18.")

    # Test 3: Check if journal entries were created
    print("Test 3: Checking if journal entries were created...")
    journal_entries = db_manager.fetch_all("SELECT * FROM journal_entries")
    assert len(journal_entries) == 2, "Incorrect number of journal entries."
    print("  - Two journal entries found (one for revenue, one for COGS).")

    # Test 4: Check if account balances were updated (optional, but good)
    print("Test 4: Checking account balances...")
    sales_revenue_balance = db_manager.fetch_one("SELECT balance FROM accounts WHERE account_name = 'Sales Revenue'")[0]
    cost_of_goods_sold_balance = db_manager.fetch_one("SELECT balance FROM accounts WHERE account_name = 'Cost of Goods Sold'")[0]

    # Sale amount is 2 * $400 = $800
    assert sales_revenue_balance == 800.0, "Sales revenue balance is incorrect."
    # Cost of goods sold is 2 * $250 = $500
    assert cost_of_goods_sold_balance == 500.0, "Cost of Goods Sold balance is incorrect."
    print("  - Account balances updated correctly.")

    print("--- Accounting Logic Test Passed! ---")

if __name__ == "__main__":
    test_accounting_logic()
