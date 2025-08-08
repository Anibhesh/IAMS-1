from database.db_manager import DatabaseManager
from database.queries import ADD_TRANSACTION, ADD_JOURNAL_ENTRY, UPDATE_ITEM_STOCK
from core.inventory_logic import InventoryLogic
from datetime import datetime
import logging

# Configure logger for this module
logger = logging.getLogger(__name__)

class AccountingLogic:
    """
    Handles all business logic related to accounting and financial reporting.
    """
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.inventory_logic = InventoryLogic()

    def record_sale(self, contact_id, items_sold):
        """
        Records a sales transaction and performs double-entry bookkeeping.
        `items_sold` is a list of tuples: (item_id, quantity, unit_price)
        """
        try:
            with self.db_manager.transaction() as (cursor, conn):
                total_amount = sum(quantity * unit_price for item_id, quantity, unit_price in items_sold)
                logger.debug(f"Calculated total sale amount: {total_amount}")

                # 1. Record the transaction
                cursor.execute(ADD_TRANSACTION, ("SALE", datetime.now().isoformat(), contact_id, total_amount))
                transaction_id = cursor.lastrowid
                logger.info(f"Recorded SALE transaction with ID {transaction_id}")

                # 2. Update inventory and record transaction items
                for item_id, quantity, unit_price in items_sold:
                    current_stock = self.inventory_logic.get_item_stock(item_id)
                    if current_stock is not None and current_stock < quantity:
                        raise ValueError(f"Insufficient stock for item {item_id} (Available: {current_stock}, Requested: {quantity})")

                    cursor.execute(UPDATE_ITEM_STOCK, (-quantity, item_id))
                    cursor.execute(
                        "INSERT INTO transaction_items (transaction_id, item_id, quantity, unit_price) VALUES (?, ?, ?, ?)",
                        (transaction_id, item_id, quantity, unit_price)
                    )
                    logger.debug(f"Updated stock and recorded item {item_id} in transaction_items")

                # 3. Perform double-entry accounting
                sales_revenue_id = self._get_account_id_in_transaction(cursor, "Sales Revenue")
                accounts_receivable_id = self._get_account_id_in_transaction(cursor, "Accounts Receivable")
                self._create_journal_entry(cursor, "Sale", transaction_id, accounts_receivable_id, sales_revenue_id, total_amount)
                logger.debug("Created journal entry for revenue")

                cost_of_goods_sold_id = self._get_account_id_in_transaction(cursor, "Cost of Goods Sold")
                inventory_account_id = self._get_account_id_in_transaction(cursor, "Inventory")

                for item_id, quantity, _ in items_sold:
                    cost_price = self.inventory_logic.get_item_cost_price(item_id)
                    if cost_price is not None:
                        cost = cost_price * quantity
                        self._create_journal_entry(cursor, "Cost of Goods Sold", transaction_id, cost_of_goods_sold_id, inventory_account_id, cost)
                        logger.debug(f"Created COGS journal entry for item {item_id} with cost {cost}")

                logger.info(f"Sale transaction {transaction_id} recorded successfully")
                return transaction_id
        except Exception as e:
            logger.error(f"Error recording sale: {e}")
            return False

    def _get_account_id_in_transaction(self, cursor, account_name):
        """Helper to get an account ID from its name within a transaction."""
        cursor.execute("SELECT id FROM accounts WHERE account_name = ?", (account_name,))
        result = cursor.fetchone()
        return result[0] if result else None

    def _get_account_type_in_transaction(self, cursor, account_id):
        """Helper to get an account type from its ID within a transaction."""
        cursor.execute("SELECT account_type FROM accounts WHERE id = ?", (account_id,))
        result = cursor.fetchone()
        return result[0] if result else None

    def _create_journal_entry(self, cursor, description, transaction_id, debit_id, credit_id, amount):
        """Helper to create a single journal entry and update account balances."""
        cursor.execute(ADD_JOURNAL_ENTRY, (transaction_id, datetime.now().isoformat(), description, debit_id, credit_id, amount))
        logger.debug(f"Journal entry created: {description}, Debit: {debit_id}, Credit: {credit_id}, Amount: {amount}")

        debit_type = self._get_account_type_in_transaction(cursor, debit_id)
        credit_type = self._get_account_type_in_transaction(cursor, credit_id)

        # Debit update logic
        if debit_type in ["ASSET", "EXPENSE"]:
            cursor.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, debit_id))
        elif debit_type in ["LIABILITY", "EQUITY", "REVENUE"]:
            cursor.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, debit_id))

        # Credit update logic
        if credit_type in ["LIABILITY", "EQUITY", "REVENUE"]:
            cursor.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, credit_id))
        elif credit_type in ["ASSET", "EXPENSE"]:
            cursor.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, credit_id))

        
def record_purchase(self, contact_id, items_purchased):
    """
    Records a purchase transaction and performs double-entry bookkeeping.
    `items_purchased` is a list of tuples: (item_id, quantity, unit_price)
    """
    try:
        with self.db_manager.transaction() as (cursor, conn):
            total_amount = sum(quantity * unit_price for item_id, quantity, unit_price in items_purchased)
            logger.debug(f"Calculated total purchase amount: {total_amount}")

            # 1. Record the transaction
            cursor.execute(ADD_TRANSACTION, ("PURCHASE", datetime.now().isoformat(), contact_id, total_amount))
            transaction_id = cursor.lastrowid
            logger.info(f"Recorded PURCHASE transaction with ID {transaction_id}")

            # 2. Update inventory and record transaction items
            for item_id, quantity, unit_price in items_purchased:
                cursor.execute(UPDATE_ITEM_STOCK, (quantity, item_id))  # Increase stock
                cursor.execute(
                    "INSERT INTO transaction_items (transaction_id, item_id, quantity, unit_price) VALUES (?, ?, ?, ?)",
                    (transaction_id, item_id, quantity, unit_price)
                )
                logger.debug(f"Updated stock and recorded item {item_id} in transaction_items")

            # 3. Perform double-entry accounting
            inventory_account_id = self._get_account_id_in_transaction(cursor, "Inventory")
            accounts_payable_id = self._get_account_id_in_transaction(cursor, "Accounts Payable")
            self._create_journal_entry(cursor, "Purchase", transaction_id, inventory_account_id, accounts_payable_id, total_amount)
            logger.debug("Created journal entry for purchase")

            logger.info(f"Purchase transaction {transaction_id} recorded successfully")
            return transaction_id
    except Exception as e:
        logger.error(f"Error recording purchase: {e}")
        return False
