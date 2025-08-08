from database.db_manager import DatabaseManager
from datetime import datetime

class ReportLogic:
    def __init__(self):
        self.db = DatabaseManager()

    def get_monthly_summary(self, year, month):
        start = f"{year}-{month:02d}-01"
        end = f"{year + 1}-01-01" if month == 12 else f"{year}-{month + 1:02d}-01"

        summary = {}

        summary["purchases"] = self.db.fetch_one("""
            SELECT SUM(total_amount) FROM transactions
            WHERE transaction_type = 'PURCHASE' AND transaction_date >= ? AND transaction_date < ?
        """, (start, end))[0] or 0.0

        summary["sales"] = self.db.fetch_one("""
            SELECT SUM(total_amount) FROM transactions
            WHERE transaction_type = 'SALE' AND transaction_date >= ? AND transaction_date < ?
        """, (start, end))[0] or 0.0

        summary["revenue"] = self.db.fetch_one("""
            SELECT SUM(amount) FROM journal_entries
            WHERE credit_account_id = (
                SELECT id FROM accounts WHERE account_name = 'Sales Revenue'
            ) AND date >= ? AND date < ?
        """, (start, end))[0] or 0.0

        summary["cogs"] = self.db.fetch_one("""
            SELECT SUM(amount) FROM journal_entries
            WHERE debit_account_id = (
                SELECT id FROM accounts WHERE account_name = 'Cost of Goods Sold'
            ) AND date >= ? AND date < ?
        """, (start, end))[0] or 0.0

        summary["profit"] = summary["revenue"] - summary["cogs"]

        summary["top_vendors"] = self.db.fetch_all("""
            SELECT c.name, COUNT(t.id) FROM transactions t
            JOIN contacts c ON t.contact_id = c.id
            WHERE t.transaction_type = 'PURCHASE' AND t.transaction_date >= ? AND t.transaction_date < ?
            GROUP BY c.name ORDER BY COUNT(t.id) DESC LIMIT 3
        """, (start, end))

        summary["top_customers"] = self.db.fetch_all("""
            SELECT c.name, COUNT(t.id) FROM transactions t
            JOIN contacts c ON t.contact_id = c.id
            WHERE t.transaction_type = 'SALE' AND t.transaction_date >= ? AND t.transaction_date < ?
            GROUP BY c.name ORDER BY COUNT(t.id) DESC LIMIT 3
        """, (start, end))

        return summary