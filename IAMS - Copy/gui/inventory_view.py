from PyQt5.QtWidgets import (
    QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView
)
from PyQt5.QtCore import Qt
from .base_view import BaseView
from core.inventory_logic import InventoryLogic

class InventoryView(BaseView):
    def __init__(self):
        super().__init__()
        self.inventory_logic = InventoryLogic()

        self.table_widget = QTableWidget()
        self.setup_table()
        self.layout.addWidget(self.table_widget)

        add_item_btn = QPushButton("Add New Item")
        add_item_btn.clicked.connect(self.add_item_dialog)
        self.layout.addWidget(add_item_btn)

        self.load_inventory_data()

    def setup_table(self):
        self.table_widget.setColumnCount(7)
        self.table_widget.setHorizontalHeaderLabels([
            "ID", "Name", "SKU", "Category", "Stock", "Cost Price", "Selling Price"
        ])
        header = self.table_widget.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)
        self.table_widget.setAlternatingRowColors(True)
        self.table_widget.setShowGrid(True)
        self.table_widget.setStyleSheet("alternate-background-color: #f9f9f9;")

    def load_inventory_data(self):
        items = self.inventory_logic.get_all_items()
        self.table_widget.setRowCount(len(items))
        for row_index, item in enumerate(items):
            for col_index, data in enumerate(item):
                cell = QTableWidgetItem(str(data))
                cell.setTextAlignment(Qt.AlignCenter)
                self.table_widget.setItem(row_index, col_index, cell)

    def add_item_dialog(self):
        print("Opening add item dialog...")