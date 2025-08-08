from PyQt5.QtWidgets import (
    QTabWidget, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QLabel, QVBoxLayout   
)
from gui.base_view import BaseView
from core.accounting_logic import AccountingLogic
from PyQt5.QtCore import Qt

class AccountingView(BaseView):
    """
    The main GUI for accounting features.
    """
    def __init__(self):
        super().__init__()
        self.accounting_logic = AccountingLogic()

        # ─── Tab Widget ───────────────────────────────
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane {
                border: none;
            }
            QTabBar::tab {
                background: #f4f6f8;
                padding: 8px 16px;
                border: 1px solid #d0d7de;
                border-bottom: none;
                font-weight: 500;
                font-family: 'Segoe UI', 'Inter', sans-serif;
            }
            QTabBar::tab:selected {
                background: white;
                border-bottom: 2px solid #2c3e50;
            }
        """)
        self.layout.addWidget(self.tab_widget)

        # ─── Tabs ─────────────────────────────────────
        self.transactions_tab = BaseView()
        self.contacts_tab = BaseView()
        self.reports_tab = BaseView()

        self.tab_widget.addTab(self.transactions_tab, "Transactions")
        self.tab_widget.addTab(self.contacts_tab, "Contacts")
        self.tab_widget.addTab(self.reports_tab, "Reports")

        self.setup_transactions_tab()
        self.setup_contacts_tab()
        self.setup_reports_tab()

    def setup_transactions_tab(self):
        layout = self.transactions_tab.layout

        self.transactions_table = QTableWidget()
        self.transactions_table.setColumnCount(4)
        self.transactions_table.setHorizontalHeaderLabels(["ID", "Type", "Date", "Amount"])
        self.transactions_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.transactions_table.setAlternatingRowColors(True)
        self.transactions_table.setStyleSheet("alternate-background-color: #f9f9f9;")

        new_transaction_btn = QPushButton("Record New Sale")
        new_transaction_btn.clicked.connect(self.record_new_sale_dialog)

        layout.addWidget(self.transactions_table)
        layout.addWidget(new_transaction_btn)

        self.load_transactions_data("SALE")

    def setup_contacts_tab(self):
        layout = self.contacts_tab.layout

        self.contacts_table = QTableWidget()
        self.contacts_table.setColumnCount(4)
        self.contacts_table.setHorizontalHeaderLabels(["ID", "Name", "Type", "Email"])
        self.contacts_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.contacts_table.setAlternatingRowColors(True)
        self.contacts_table.setStyleSheet("alternate-background-color: #f9f9f9;")

        layout.addWidget(self.contacts_table)
        self.load_contacts_data()

    def setup_reports_tab(self):
        layout = self.reports_tab.layout

        label = QLabel("Reports Section (Not yet implemented)")
        label.setStyleSheet("font-size: 14px; color: #555;")
        layout.addWidget(label)

        profit_loss_btn = QPushButton("Generate Profit & Loss")
        layout.addWidget(profit_loss_btn)

    def load_transactions_data(self, transaction_type):
        query = "SELECT id, transaction_type, transaction_date, total_amount FROM transactions WHERE transaction_type = ?"
        transactions = self.accounting_logic.db_manager.fetch_all(query, (transaction_type,))
        self.transactions_table.setRowCount(len(transactions))

        for row_index, trans in enumerate(transactions):
            for col_index, data in enumerate(trans):
                cell = QTableWidgetItem(str(data))
                cell.setTextAlignment(Qt.AlignCenter)
                self.transactions_table.setItem(row_index, col_index, cell)

    def load_contacts_data(self):
        query = "SELECT id, name, contact_type, email FROM contacts"
        contacts = self.accounting_logic.db_manager.fetch_all(query)
        self.contacts_table.setRowCount(len(contacts))

        for row_index, contact in enumerate(contacts):
            for col_index, data in enumerate(contact):
                cell = QTableWidgetItem(str(data))
                cell.setTextAlignment(Qt.AlignCenter)
                self.contacts_table.setItem(row_index, col_index, cell)

    def record_new_sale_dialog(self):
        print("Opening record new sale dialog...")