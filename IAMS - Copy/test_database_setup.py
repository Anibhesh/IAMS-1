from database.db_manager import DatabaseManager
from database.queries import (
    ADD_CONTACT,
    ADD_ITEM,
    ADD_TRANSACTION,
    ADD_JOURNAL_ENTRY,
    TRANSACTION_TYPE_PURCHASE,
    TRANSACTION_TYPE_SALE
)

def test_sales_transaction():
    db = DatabaseManager()

    # ─── Add Sample Customer ───────────────────────────
    customer_data = ("HealthCare Pharmacy", "CUSTOMER", "pharma@healthcare.com", "9811000000", "Pokhara")
    customer_id = db.execute_query(ADD_CONTACT, customer_data)
    print(f"✅ Customer added with ID: {customer_id}")

    # ─── Ensure Item Exists ────────────────────────────
    item = db.fetch_one("SELECT id, selling_price, cost_price FROM items WHERE sku = ?", ("PARA001",))
    if not item:
        print("❌ Item 'PARA001' not found. Run purchase test first.")
        return
    item_id, selling_price, cost_price = item

    quantity_sold = 20
    total_sale = quantity_sold * selling_price
    total_cost = quantity_sold * cost_price

    # ─── Add Sale Transaction ──────────────────────────
    transaction_data = (TRANSACTION_TYPE_SALE, "2025-08-08", customer_id, total_sale)
    transaction_id = db.execute_query(ADD_TRANSACTION, transaction_data)
    print(f"✅ Sale transaction added with ID: {transaction_id}")

    # ─── Fetch Account IDs ─────────────────────────────
    inventory_id = db.fetch_one("SELECT id FROM accounts WHERE account_name = ?", ("Inventory",))[0]
    revenue_id = db.fetch_one("SELECT id FROM accounts WHERE account_name = ?", ("Sales Revenue",))[0]
    cogs_id = db.fetch_one("SELECT id FROM accounts WHERE account_name = ?", ("Cost of Goods Sold",))[0]
    cash_id = db.fetch_one("SELECT id FROM accounts WHERE account_name = ?", ("Cash",))[0]

    # ─── Journal Entry: Record Revenue ─────────────────
    db.execute_query(ADD_JOURNAL_ENTRY, (
        transaction_id,
        "2025-08-08",
        "Sale of Paracetamol",
        cash_id,
        revenue_id,
        total_sale
    ))

    # ─── Journal Entry: Record COGS ────────────────────
    db.execute_query(ADD_JOURNAL_ENTRY, (
        transaction_id,
        "2025-08-08",
        "COGS for Paracetamol",
        cogs_id,
        inventory_id,
        total_cost
    ))

    print(f"✅ Journal entries for sale recorded.")

    # ─── Mini Sales Report ─────────────────────────────
    print("\n📊 Sales Summary:")
    print("Customer:", db.fetch_one("SELECT name FROM contacts WHERE id = ?", (customer_id,))[0])
    print("Item Sold:", "Paracetamol")
    print("Quantity:", quantity_sold)
    print("Total Sale:", total_sale)
    print("Total Cost:", total_cost)
    print("Profit:", total_sale - total_cost)

if __name__ == "__main__":
    test_sales_transaction()
