from database.db_manager import DatabaseManager
from datetime import datetime

def get_month_range(year, month):
    start = f"{year}-{month:02d}-01"
    if month == 12:
        end = f"{year + 1}-01-01"
    else:
        end = f"{year}-{month + 1:02d}-01"
    return start, end

def generate_monthly_report(year, month):
    db = DatabaseManager()
    start_date, end_date = get_month_range(year, month)

    print(f"\n📅 Monthly Report for {datetime.strptime(start_date, '%Y-%m-%d').strftime('%B %Y')}")
    print("────────────────────────────────────────────")

    # ─── Total Purchases ───────────────────────────────
    total_purchases = db.fetch_one("""
        SELECT SUM(total_amount) FROM transactions
        WHERE transaction_type = 'PURCHASE' AND transaction_date >= ? AND transaction_date < ?
    """, (start_date, end_date))[0] or 0.0

    # ─── Total Sales ───────────────────────────────────
    total_sales = db.fetch_one("""
        SELECT SUM(total_amount) FROM transactions
        WHERE transaction_type = 'SALE' AND transaction_date >= ? AND transaction_date < ?
    """, (start_date, end_date))[0] or 0.0

    # ─── Total Revenue ─────────────────────────────────
    revenue = db.fetch_one("""
        SELECT SUM(amount) FROM journal_entries
        WHERE credit_account_id = (
            SELECT id FROM accounts WHERE account_name = 'Sales Revenue'
        ) AND date >= ? AND date < ?
    """, (start_date, end_date))[0] or 0.0

    # ─── Total Expense (COGS) ──────────────────────────
    expense = db.fetch_one("""
        SELECT SUM(amount) FROM journal_entries
        WHERE debit_account_id = (
            SELECT id FROM accounts WHERE account_name = 'Cost of Goods Sold'
        ) AND date >= ? AND date < ?
    """, (start_date, end_date))[0] or 0.0

    # ─── Top Vendors ───────────────────────────────────
    top_vendors = db.fetch_all("""
        SELECT c.name, COUNT(t.id) as tx_count
        FROM transactions t
        JOIN contacts c ON t.contact_id = c.id
        WHERE t.transaction_type = 'PURCHASE' AND t.transaction_date >= ? AND t.transaction_date < ?
        GROUP BY c.name ORDER BY tx_count DESC LIMIT 3
    """, (start_date, end_date))

    # ─── Top Customers ─────────────────────────────────
    top_customers = db.fetch_all("""
        SELECT c.name, COUNT(t.id) as tx_count
        FROM transactions t
        JOIN contacts c ON t.contact_id = c.id
        WHERE t.transaction_type = 'SALE' AND t.transaction_date >= ? AND t.transaction_date < ?
        GROUP BY c.name ORDER BY tx_count DESC LIMIT 3
    """, (start_date, end_date))

    # ─── Print Summary ─────────────────────────────────
    print(f"🛒 Total Purchases: NPR {total_purchases:.2f}")
    print(f"💰 Total Sales:     NPR {total_sales:.2f}")
    print(f"📈 Revenue:         NPR {revenue:.2f}")
    print(f"📉 COGS:            NPR {expense:.2f}")
    print(f"📊 Gross Profit:    NPR {revenue - expense:.2f}")

    print("\n🏆 Top Vendors:")
    for name, count in top_vendors:
        print(f"  - {name}: {count} purchases")

    print("\n🧑‍💼 Top Customers:")
    for name, count in top_customers:
        print(f"  - {name}: {count} sales")

if __name__ == "__main__":
    generate_monthly_report(2025, 4)  # Example: Asadh = July (month 4 in Nepali calendar)