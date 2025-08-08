# db_manager.py

import sqlite3
from contextlib import contextmanager

# Try to use DATABASE_NAME from config if available; otherwise fall back to a default.
try:
    from config import DATABASE_NAME as _DB_NAME
except Exception:
    _DB_NAME = "iams.sqlite3"


class DatabaseManager:
    """
    Manages SQLite connection, initializes ERP schema, and provides transaction-safe helpers.
    """

    def __init__(self, db_path: str | None = None):
        self.db_path = db_path or _DB_NAME
        self.initialize_database()

    @contextmanager
    def transaction(self):
        """
        Context manager yielding (cursor, connection) with FK enforcement and auto-commit/rollback.
        """
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA synchronous = NORMAL;")
        cursor = conn.cursor()
        try:
            yield cursor, conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # ---- Simple helpers -----------------------------------------------------

    def execute(self, query: str, params: tuple = ()):
        with self.transaction() as (c, _):
            c.execute(query, params)
            return c.lastrowid

    def executemany(self, query: str, seq_of_params: list[tuple]):
        with self.transaction() as (c, _):
            c.executemany(query, seq_of_params)

    def fetch_all(self, query: str, params: tuple = ()):
        with self.transaction() as (c, _):
            c.execute(query, params)
            return c.fetchall()

    def fetch_one(self, query: str, params: tuple = ()):
        with self.transaction() as (c, _):
            c.execute(query, params)
            return c.fetchone()

    def fetch_val(self, query: str, params: tuple = (), default=None):
        row = self.fetch_one(query, params)
        return row[0] if row and len(row) else default

    # ---- Initialization ------------------------------------------------------

    def initialize_database(self):
        """
        Bootstraps the entire schema in a single executescript call, then seeds defaults.
        """
        with self.transaction() as (c, _):
            c.executescript(self._schema_sql())
            self._seed_units(c)
            self._seed_ledger_accounts(c)
            self._seed_roles(c)
            self._seed_taxes(c)
            self._seed_payment_terms(c)

    # ---- Schema --------------------------------------------------------------

    def _schema_sql(self) -> str:
        """
        IMPORTANT:
          - All SQL must remain inside this triple-quoted string.
          - End every statement with a semicolon ';'.
          - Indices must come after every CREATE TABLE.
        """
        return """
        PRAGMA foreign_keys = ON;

        -- Core master data
        CREATE TABLE IF NOT EXISTS Companies (
            company_id            INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name          TEXT NOT NULL,
            company_code          TEXT UNIQUE,
            registered_address    TEXT,
            corporate_address     TEXT,
            gst_number            TEXT,
            pan_number            TEXT,
            drug_license_number   TEXT,
            drug_license_expiry   TEXT,
            narcotics_license_number TEXT,
            narcotics_license_expiry TEXT,
            wholesale_license_number TEXT,
            wholesale_license_expiry TEXT,
            contact_person        TEXT,
            phone                 TEXT,
            email                 TEXT,
            logo                  TEXT,
            financial_year_start  TEXT,
            currency              TEXT DEFAULT 'NPR',
            timezone              TEXT DEFAULT 'Asia/Kathmandu',
            is_active             INTEGER DEFAULT 1,
            created_date          TEXT DEFAULT (datetime('now')),
            modified_date         TEXT
        );

        CREATE TABLE IF NOT EXISTS Branches (
            branch_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id    INTEGER NOT NULL,
            branch_name   TEXT NOT NULL,
            branch_code   TEXT,
            address       TEXT,
            city          TEXT,
            state         TEXT,
            pincode       TEXT,
            phone         TEXT,
            email         TEXT,
            is_warehouse  INTEGER DEFAULT 0,
            is_retail_outlet INTEGER DEFAULT 0,
            is_active     INTEGER DEFAULT 1,
            created_date  TEXT DEFAULT (datetime('now')),
            modified_date TEXT,
            FOREIGN KEY (company_id) REFERENCES Companies(company_id) ON DELETE CASCADE
        );

        -- Users and roles
        CREATE TABLE IF NOT EXISTS Roles (
            role_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            role_name    TEXT UNIQUE NOT NULL,
            description  TEXT,
            is_active    INTEGER DEFAULT 1,
            created_date TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS Users (
            user_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id   INTEGER NOT NULL,
            branch_id    INTEGER,
            username     TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name    TEXT,
            email        TEXT,
            phone        TEXT,
            is_active    INTEGER DEFAULT 1,
            last_login   TEXT,
            created_date TEXT DEFAULT (datetime('now')),
            modified_date TEXT,
            FOREIGN KEY (company_id) REFERENCES Companies(company_id) ON DELETE CASCADE,
            FOREIGN KEY (branch_id)  REFERENCES Branches(branch_id)  ON DELETE SET NULL
        );

        CREATE TABLE IF NOT EXISTS UserRoles (
            user_id INTEGER NOT NULL,
            role_id INTEGER NOT NULL,
            PRIMARY KEY (user_id, role_id),
            FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE,
            FOREIGN KEY (role_id) REFERENCES Roles(role_id) ON DELETE CASCADE
        );

        -- Employees
        CREATE TABLE IF NOT EXISTS Employees (
            employee_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id    INTEGER NOT NULL,
            branch_id     INTEGER,
            employee_code TEXT UNIQUE,
            first_name    TEXT,
            last_name     TEXT,
            phone         TEXT,
            email         TEXT,
            designation   TEXT,
            is_active     INTEGER DEFAULT 1,
            joined_date   TEXT,
            created_date  TEXT DEFAULT (datetime('now')),
            modified_date TEXT,
            FOREIGN KEY (company_id) REFERENCES Companies(company_id) ON DELETE CASCADE,
            FOREIGN KEY (branch_id)  REFERENCES Branches(branch_id)  ON DELETE SET NULL
        );

        -- Units
        CREATE TABLE IF NOT EXISTS Units (
            unit_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            unit_name TEXT UNIQUE NOT NULL,
            symbol    TEXT UNIQUE
        );

        -- Categories
        CREATE TABLE IF NOT EXISTS Categories (
            category_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            parent_id     INTEGER,
            category_name TEXT UNIQUE NOT NULL,
            is_active     INTEGER DEFAULT 1,
            FOREIGN KEY (parent_id) REFERENCES Categories(category_id) ON DELETE SET NULL
        );

        -- Taxes (must exist before Items)
        CREATE TABLE IF NOT EXISTS Taxes (
            tax_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            tax_name   TEXT UNIQUE NOT NULL,
            rate       REAL NOT NULL,
            is_compound INTEGER DEFAULT 0,
            is_active  INTEGER DEFAULT 1
        );

        -- Payment terms
        CREATE TABLE IF NOT EXISTS PaymentTerms (
            term_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            term_name   TEXT UNIQUE NOT NULL,
            days        INTEGER NOT NULL
        );

        -- Payments
        CREATE TABLE IF NOT EXISTS Payments (
            payment_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            party_type   TEXT NOT NULL,
            party_id     INTEGER NOT NULL,
            reference_no TEXT,
            payment_date TEXT NOT NULL,
            amount       REAL NOT NULL,
            method       TEXT,
            notes        TEXT
        );

        -- Suppliers & Customers
        CREATE TABLE IF NOT EXISTS Suppliers (
            supplier_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_code TEXT UNIQUE,
            supplier_name TEXT NOT NULL,
            address       TEXT,
            phone         TEXT,
            email         TEXT,
            gst_number    TEXT,
            is_active     INTEGER DEFAULT 1,
            created_date  TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS Customers (
            customer_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_code TEXT UNIQUE,
            customer_name TEXT NOT NULL,
            address       TEXT,
            phone         TEXT,
            email         TEXT,
            gst_number    TEXT,
            credit_limit  REAL DEFAULT 0,
            is_active     INTEGER DEFAULT 1,
            created_date  TEXT DEFAULT (datetime('now'))
        );

        -- Items and Batches
        CREATE TABLE IF NOT EXISTS Items (
            item_id        INTEGER PRIMARY KEY AUTOINCREMENT,
            sku            TEXT UNIQUE,
            item_name      TEXT NOT NULL,
            category_id    INTEGER,
            base_unit_id   INTEGER NOT NULL,
            hsn_sac        TEXT,
            tax_id         INTEGER,
            mrp            REAL,
            purchase_price REAL,
            sale_price     REAL,
            reorder_level  REAL DEFAULT 0,
            is_active      INTEGER DEFAULT 1,
            created_date   TEXT DEFAULT (datetime('now')),
            modified_date  TEXT,
            FOREIGN KEY (category_id)  REFERENCES Categories(category_id) ON DELETE SET NULL,
            FOREIGN KEY (base_unit_id) REFERENCES Units(unit_id)      ON DELETE RESTRICT,
            FOREIGN KEY (tax_id)       REFERENCES Taxes(tax_id)       ON DELETE SET NULL
        );

        CREATE TABLE IF NOT EXISTS Batches (
            batch_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id       INTEGER NOT NULL,
            batch_number  TEXT,
            mfg_date      TEXT,
            exp_date      TEXT,
            supplier_id   INTEGER,
            quantity      REAL DEFAULT 0,
            created_date  TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (item_id)     REFERENCES Items(item_id)      ON DELETE CASCADE,
            FOREIGN KEY (supplier_id) REFERENCES Suppliers(supplier_id) ON DELETE SET NULL
        );

        -- Purchase flow
        CREATE TABLE IF NOT EXISTS PurchaseOrders (
            po_id         INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id   INTEGER NOT NULL,
            po_number     TEXT UNIQUE,
            po_date       TEXT NOT NULL,
            expected_date TEXT,
            status        TEXT DEFAULT 'OPEN',
            notes         TEXT,
            created_date  TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (supplier_id) REFERENCES Suppliers(supplier_id) ON DELETE RESTRICT
        );

        CREATE TABLE IF NOT EXISTS PurchaseOrderItems (
            poi_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            po_id      INTEGER NOT NULL,
            item_id    INTEGER NOT NULL,
            quantity   REAL NOT NULL,
            unit_price REAL NOT NULL,
            discount   REAL DEFAULT 0,
            tax_id     INTEGER,
            FOREIGN KEY (po_id)   REFERENCES PurchaseOrders(po_id) ON DELETE CASCADE,
            FOREIGN KEY (item_id) REFERENCES Items(item_id)        ON DELETE RESTRICT,
            FOREIGN KEY (tax_id)  REFERENCES Taxes(tax_id)         ON DELETE SET NULL
        );

        CREATE TABLE IF NOT EXISTS Purchases (
            purchase_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id      INTEGER NOT NULL,
            invoice_number   TEXT,
            invoice_date     TEXT NOT NULL,
            receipt_number   TEXT,
            receipt_date     TEXT,
            status           TEXT DEFAULT 'POSTED',
            subtotal         REAL DEFAULT 0,
            tax_total        REAL DEFAULT 0,
            discount_total   REAL DEFAULT 0,
            grand_total      REAL DEFAULT 0,
            created_date     TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (supplier_id) REFERENCES Suppliers(supplier_id) ON DELETE RESTRICT
        );

        CREATE TABLE IF NOT EXISTS PurchaseItems (
            purchase_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            purchase_id      INTEGER NOT NULL,
            item_id          INTEGER NOT NULL,
            batch_id         INTEGER,
            quantity         REAL NOT NULL,
            unit_price       REAL NOT NULL,
            discount         REAL DEFAULT 0,
            tax_id           INTEGER,
            line_total       REAL DEFAULT 0,
            FOREIGN KEY (purchase_id) REFERENCES Purchases(purchase_id) ON DELETE CASCADE,
            FOREIGN KEY (item_id)     REFERENCES Items(item_id)        ON DELETE RESTRICT,
            FOREIGN KEY (batch_id)    REFERENCES Batches(batch_id)     ON DELETE SET NULL,
            FOREIGN KEY (tax_id)      REFERENCES Taxes(tax_id)         ON DELETE SET NULL
        );

        -- Sales flow
        CREATE TABLE IF NOT EXISTS Sales (
            sale_id        INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id    INTEGER,
            invoice_number TEXT UNIQUE,
            invoice_date   TEXT NOT NULL,
            status         TEXT DEFAULT 'POSTED',
            subtotal       REAL DEFAULT 0,
            tax_total      REAL DEFAULT 0,
            discount_total REAL DEFAULT 0,
            grand_total    REAL DEFAULT 0,
            created_date   TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (customer_id) REFERENCES Customers(customer_id) ON DELETE SET NULL
        );

        CREATE TABLE IF NOT EXISTS SaleItems (
            sale_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            sale_id      INTEGER NOT NULL,
            item_id      INTEGER NOT NULL,
            batch_id     INTEGER,
            quantity     REAL NOT NULL,
            unit_price   REAL NOT NULL,
            discount     REAL DEFAULT 0,
            tax_id       INTEGER,
            line_total   REAL DEFAULT 0,
            FOREIGN KEY (sale_id)   REFERENCES Sales(sale_id)     ON DELETE CASCADE,
            FOREIGN KEY (item_id)   REFERENCES Items(item_id)     ON DELETE RESTRICT,
            FOREIGN KEY (batch_id)  REFERENCES Batches(batch_id)  ON DELETE SET NULL,
            FOREIGN KEY (tax_id)    REFERENCES Taxes(tax_id)      ON DELETE SET NULL
        );

        -- Inventory movements
        CREATE TABLE IF NOT EXISTS InventoryMovements (
            movement_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id       INTEGER NOT NULL,
            batch_id      INTEGER,
            ref_type      TEXT NOT NULL,
            ref_id        INTEGER,
            direction     TEXT NOT NULL,
            quantity      REAL NOT NULL,
            movement_date TEXT DEFAULT (datetime('now')),
            notes         TEXT,
            FOREIGN KEY (item_id)  REFERENCES Items(item_id)    ON DELETE RESTRICT,
            FOREIGN KEY (batch_id) REFERENCES Batches(batch_id) ON DELETE SET NULL
        );

        -- Accounting
        CREATE TABLE IF NOT EXISTS Ledger (
            ledger_id        INTEGER PRIMARY KEY AUTOINCREMENT,
            ledger_name      TEXT UNIQUE NOT NULL,
            ledger_code      TEXT UNIQUE,
            account_type     TEXT NOT NULL,
            opening_balance  REAL DEFAULT 0,
            current_balance  REAL DEFAULT 0,
            is_active        INTEGER DEFAULT 1,
            created_date     TEXT DEFAULT (datetime('now')),
            modified_date    TEXT
        );

        CREATE TABLE IF NOT EXISTS JournalEntries (
            journal_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            journal_date  TEXT NOT NULL,
            memo          TEXT,
            created_date  TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS JournalLines (
            line_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            journal_id  INTEGER NOT NULL,
            ledger_id   INTEGER NOT NULL,
            debit       REAL DEFAULT 0,
            credit      REAL DEFAULT 0,
            FOREIGN KEY (journal_id) REFERENCES JournalEntries(journal_id) ON DELETE CASCADE,
            FOREIGN KEY (ledger_id)  REFERENCES Ledger(ledger_id)         ON DELETE RESTRICT
        );

        -- Audit and settings
        CREATE TABLE IF NOT EXISTS AuditLogs (
            audit_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id      INTEGER,
            action       TEXT NOT NULL,
            entity_type  TEXT NOT NULL,
            entity_id    INTEGER,
            timestamp    TEXT DEFAULT (datetime('now')),
            details      TEXT,
            FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE SET NULL
        );

        CREATE TABLE IF NOT EXISTS Settings (
            key          TEXT PRIMARY KEY,
            value        TEXT,
            modified_date TEXT
        );

        -- Indices (run after all tables exist)
        CREATE INDEX IF NOT EXISTS idx_branches_company          ON Branches(company_id);
        CREATE INDEX IF NOT EXISTS idx_users_company             ON Users(company_id);
        CREATE INDEX IF NOT EXISTS idx_users_branch              ON Users(branch_id);
        CREATE INDEX IF NOT EXISTS idx_items_category            ON Items(category_id);
        CREATE INDEX IF NOT EXISTS idx_items_tax                 ON Items(tax_id);
        CREATE INDEX IF NOT EXISTS idx_batches_item              ON Batches(item_id);
        CREATE INDEX IF NOT EXISTS idx_purchase_items_purchase   ON PurchaseItems(purchase_id);
        CREATE INDEX IF NOT EXISTS idx_sale_items_sale           ON SaleItems(sale_id);
        CREATE INDEX IF NOT EXISTS idx_inventory_movements_item  ON InventoryMovements(item_id);
        CREATE INDEX IF NOT EXISTS idx_journal_lines_ledger      ON JournalLines(ledger_id);
        """

    # ---- Seeds ---------------------------------------------------------------

    def _seed_units(self, c):
        c.execute("""
            INSERT OR IGNORE INTO Units (unit_name, symbol) VALUES
            ('piece','pcs'),
            ('box','box'),
            ('kilogram','kg'),
            ('gram','g'),
            ('milliliter','ml'),
            ('liter','l')
        """)

    def _seed_ledger_accounts(self, c):
        c.execute("""
            CREATE TABLE IF NOT EXISTS Ledger (
                ledger_id        INTEGER PRIMARY KEY AUTOINCREMENT,
                ledger_name      TEXT UNIQUE NOT NULL,
                ledger_code      TEXT UNIQUE,
                account_type     TEXT NOT NULL,
                opening_balance  REAL DEFAULT 0,
                current_balance  REAL DEFAULT 0,
                is_active        INTEGER DEFAULT 1,
                created_date     TEXT DEFAULT (datetime('now')),
                modified_date    TEXT
            )
        """)
        defaults = [
            ("Cash", "CASH", "ASSET"),
            ("Inventory", "INV", "ASSET"),
            ("Accounts Receivable", "AR", "ASSET"),
            ("Accounts Payable", "AP", "LIABILITY"),
            ("Sales Revenue", "SR", "REVENUE"),
            ("COGS", "COGS", "EXPENSE"),
            ("Owner's Equity", "OE", "EQUITY"),
        ]
        for name, code, acc_type in defaults:
            c.execute("""
                INSERT OR IGNORE INTO Ledger
                (ledger_name, ledger_code, account_type, opening_balance, current_balance, is_active, created_date)
                VALUES (?, ?, ?, 0.0, 0.0, 1, datetime('now'))
            """, (name, code, acc_type))

    def _seed_roles(self, c):
        roles = ["Admin", "Manager", "Sales", "Purchasing", "Accounting", "Viewer"]
        for r in roles:
            c.execute("INSERT OR IGNORE INTO Roles (role_name) VALUES (?)", (r,))

    def _seed_taxes(self, c):
        taxes = [
            ("VAT 13%", 13.0, 0, 1),
            ("Zero Rated", 0.0, 0, 1),
        ]
        for name, rate, is_compound, is_active in taxes:
            c.execute("""
                INSERT OR IGNORE INTO Taxes (tax_name, rate, is_compound, is_active)
                VALUES (?, ?, ?, ?)
            """, (name, rate, is_compound, is_active))

    def _seed_payment_terms(self, c):
        terms = [
            ("Due on Receipt", 0),
            ("Net 7", 7),
            ("Net 15", 15),
            ("Net 30", 30),
        ]
        for name, days in terms:
            c.execute("""
                INSERT OR IGNORE INTO PaymentTerms (term_name, days) VALUES (?, ?)
            """, (name, days))


# Optional: quick smoke test when run directly
if __name__ == "__main__":
    db = DatabaseManager()
    with db.transaction() as (c, _):
        c.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
        print("Initialized tables:", [r[0] for r in c.fetchall()])