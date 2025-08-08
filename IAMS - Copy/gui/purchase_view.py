from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QMessageBox
)
from PyQt5.QtCore import Qt
from gui.base_view import BaseView
from core.accounting_logic import AccountingLogic

class PurchaseView(BaseView):
    """
    GUI view for recording purchase transactions.
    """
    def __init__(self, parent=None):
        super().__init__()
        self.accounting_logic = AccountingLogic()
        self.items_purchased = []

        # ─── Vendor Selection ─────────────────────────
        vendor_label = QLabel("Vendor")
        vendor_label.setStyleSheet("font-size: 14px; font-weight: 500; color: #2c3e50;")
        self.vendor_dropdown = QComboBox()
        self.vendor_dropdown.addItem("Select Vendor")  # TODO: Populate from DB
        self.layout.addWidget(vendor_label)
        self.layout.addWidget(self.vendor_dropdown)

        # ─── Item Entry ───────────────────────────────
        self.item_id_input = QLineEdit()
        self.quantity_input = QLineEdit()
        self.unit_price_input = QLineEdit()

        self.layout.addWidget(QLabel("Item ID"))
        self.layout.addWidget(self.item_id_input)
        self.layout.addWidget(QLabel("Quantity"))
        self.layout.addWidget(self.quantity_input)
        self.layout.addWidget(QLabel("Unit Price"))
        self.layout.addWidget(self.unit_price_input)

        # ─── Add Item Button ──────────────────────────
        add_item_btn = QPushButton("Add Item")
        add_item_btn.clicked.connect(self.add_item_to_list)
        self.layout.addWidget(add_item_btn)

        # ─── Item Table ───────────────────────────────
        self.item_table = QTableWidget(0, 3)
        self.item_table.setHorizontalHeaderLabels(["Item ID", "Quantity", "Unit Price"])
        self.item_table.setAlternatingRowColors(True)
        self.item_table.setStyleSheet("alternate-background-color: #f9f9f9;")
        self.layout.addWidget(self.item_table)

        # ─── Submit & Cancel Buttons ──────────────────
        btn_layout = QHBoxLayout()
        submit_btn = QPushButton("Submit Purchase")
        submit_btn.clicked.connect(self.submit_purchase)
        cancel_btn = QPushButton("Clear")
        cancel_btn.clicked.connect(self.clear_form)
        btn_layout.addWidget(submit_btn)
        btn_layout.addWidget(cancel_btn)
        self.layout.addLayout(btn_layout)

    def add_item_to_list(self):
        item_id = self.item_id_input.text()
        quantity = self.quantity_input.text()
        unit_price = self.unit_price_input.text()

        if not item_id or not quantity or not unit_price:
            QMessageBox.warning(self, "Input Error", "All fields are required.")
            return

        try:
            quantity = int(quantity)
            unit_price = float(unit_price)
        except ValueError:
            QMessageBox.warning(self, "Input Error", "Quantity must be integer and price must be numeric.")
            return

        self.items_purchased.append((item_id, quantity, unit_price))
        row = self.item_table.rowCount()
        self.item_table.insertRow(row)
        self.item_table.setItem(row, 0, QTableWidgetItem(item_id))
        self.item_table.setItem(row, 1, QTableWidgetItem(str(quantity)))
        self.item_table.setItem(row, 2, QTableWidgetItem(str(unit_price)))

        self.item_id_input.clear()
        self.quantity_input.clear()
        self.unit_price_input.clear()

    def submit_purchase(self):
        vendor_index = self.vendor_dropdown.currentIndex()
        if vendor_index == 0:
            QMessageBox.warning(self, "Vendor Error", "Please select a vendor.")
            return

        contact_id = self.vendor_dropdown.currentData()  # Assuming contact_id is set as item data
        success = self.accounting_logic.record_purchase(contact_id, self.items_purchased)
        if success:
            QMessageBox.information(self, "Success", "Purchase recorded successfully.")
            self.clear_form()
        else:
            QMessageBox.critical(self, "Error", "Failed to record purchase.")

    def clear_form(self):
        self.item_id_input.clear()
        self.quantity_input.clear()
        self.unit_price_input.clear()
        self.item_table.setRowCount(0)
        self.items_purchased.clear()
        self.vendor_dropdown.setCurrentIndex(0)