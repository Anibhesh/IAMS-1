# ─── Item Queries ─────────────────────────────────────────────
GET_ALL_ITEMS = "SELECT * FROM items"

ADD_ITEM = """
    INSERT INTO items (name, sku, description, category, stock_quantity, cost_price, selling_price)
    VALUES (?, ?, ?, ?, ?, ?, ?)
"""

UPDATE_ITEM_STOCK = """
    UPDATE items SET stock_quantity = stock_quantity + ? WHERE id = ?
"""

# ─── Contact Queries ──────────────────────────────────────────
CREATE_CONTACTS_TABLE = """
    CREATE TABLE IF NOT EXISTS contacts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        contact_type TEXT CHECK(contact_type IN ('CUSTOMER', 'VENDOR')) NOT NULL,
        email TEXT,
        phone TEXT,
        address TEXT
    );
"""

GET_ALL_CONTACTS = "SELECT * FROM contacts WHERE contact_type = ?"

ADD_CONTACT = """
    INSERT INTO contacts (name, contact_type, email, phone, address)
    VALUES (?, ?, ?, ?, ?)
"""

# ─── Transaction Queries ──────────────────────────────────────
GET_ALL_TRANSACTIONS = "SELECT * FROM transactions WHERE transaction_type = ?"

ADD_TRANSACTION = """
    INSERT INTO transactions (transaction_type, transaction_date, contact_id, total_amount)
    VALUES (?, ?, ?, ?)
"""

# ─── Journal Entry Queries ────────────────────────────────────
CREATE_JOURNAL_ENTRIES_TABLE = """
    CREATE TABLE IF NOT EXISTS journal_entries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        transaction_id INTEGER,
        date TEXT,
        description TEXT,
        debit_account_id INTEGER,
        credit_account_id INTEGER,
        amount REAL,
        FOREIGN KEY (transaction_id) REFERENCES transactions(id)
    );
"""

ADD_JOURNAL_ENTRY = """
    INSERT INTO journal_entries (transaction_id, date, description, debit_account_id, credit_account_id, amount)
    VALUES (?, ?, ?, ?, ?, ?)
"""

# ─── Accounting Queries ───────────────────────────────────────
GET_ACCOUNT_BALANCE = "SELECT balance FROM accounts WHERE id = ?"

GET_TOTAL_REVENUE = "SELECT SUM(amount) FROM journal_entries WHERE credit_account_id = ?"

GET_TOTAL_EXPENSE = "SELECT SUM(amount) FROM journal_entries WHERE debit_account_id = ?"

# ─── Constants ────────────────────────────────────────────────
TRANSACTION_TYPE_PURCHASE = "PURCHASE"
TRANSACTION_TYPE_SALE = "SALE"

ACCOUNT_SALES_REVENUE = "Sales Revenue"
