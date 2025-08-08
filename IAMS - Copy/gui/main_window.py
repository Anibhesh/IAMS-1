from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget,
    QTreeWidget, QTreeWidgetItem, QLabel, QLineEdit, QPushButton,
    QFrame, QSizePolicy, QSpacerItem
)
from PyQt5.QtCore import Qt
from .dashboard_view import DashboardView
from .inventory_view import InventoryView
from .purchase_view import PurchaseView
from .accounting_view import AccountingView
from .report_view import ReportView

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("IAMS")
        self.setGeometry(100, 100, 1400, 800)

        # ─── Central Widget ─────────────────────────────
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)

        # ─── Header Bar ────────────────────────────────
        header_frame = QFrame()
        header_frame.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border-bottom: 1px solid #e0e0e0;
                padding: 10px;
            }
        """)
        header_layout = QHBoxLayout(header_frame)

        title = QLabel("📊 IAMS")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2c3e50;")
        header_layout.addWidget(title)

        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Search items, customers...")
        self.search_bar.setFixedWidth(300)
        self.search_bar.setStyleSheet("""
            QLineEdit {
                padding: 6px;
                border: 1px solid #ccc;
                border-radius: 6px;
            }
        """)
        header_layout.addWidget(self.search_bar)

        header_layout.addItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))

        user_label = QLabel("👤 Admin User")
        branch_label = QLabel("📍 Pokhara Branch")
        user_label.setStyleSheet("color: #555;")
        branch_label.setStyleSheet("color: #555;")
        header_layout.addWidget(user_label)
        header_layout.addWidget(branch_label)

        self.main_layout.addWidget(header_frame)

        # ─── Main Body ─────────────────────────────────
        self.body_layout = QHBoxLayout()
        self.main_layout.addLayout(self.body_layout)

        # ─── Sidebar ──────────────────────────────────
        self.sidebar = QTreeWidget()
        self.sidebar.setHeaderHidden(True)
        self.sidebar.setFixedWidth(220)
        self.sidebar.setStyleSheet("""
            QTreeWidget {
                background-color: #f8f9fa;
                border-right: 1px solid #e0e0e0;
            }
            QTreeWidget::item {
                padding: 8px;
            }
            QTreeWidget::item:selected {
                background-color: #d0e7ff;
                color: #007bff;
            }
        """)

        # ─── Views ─────────────────────────────────────
        self.views = {
            "Dashboard": DashboardView(),
            "Inventory": InventoryView(),
            "Purchase": PurchaseView(),
            "Accounting": AccountingView(),
            "Monthly Report": ReportView()
        }

        # ─── Sidebar Items ─────────────────────────────
        for label in self.views.keys():
            self.sidebar.addTopLevelItem(QTreeWidgetItem([label]))

        masters = QTreeWidgetItem(["Masters"])
        masters.addChild(QTreeWidgetItem(["Customers"]))
        masters.addChild(QTreeWidgetItem(["Suppliers"]))
        masters.addChild(QTreeWidgetItem(["Items"]))
        masters.addChild(QTreeWidgetItem(["Employees"]))
        self.sidebar.addTopLevelItem(masters)

        self.sidebar.itemClicked.connect(self.handle_sidebar_click)
        self.body_layout.addWidget(self.sidebar)

        # ─── Content Area ──────────────────────────────
        self.stacked_widget = QStackedWidget()
        for view in self.views.values():
            self.stacked_widget.addWidget(view)
        self.body_layout.addWidget(self.stacked_widget)

        # ─── Default View ──────────────────────────────
        self.switch_view("Dashboard")

    def handle_sidebar_click(self, item):
        label = item.text(0)
        if label in self.views:
            self.switch_view(label)

    def switch_view(self, label):
        index = list(self.views.keys()).index(label)
        self.stacked_widget.setCurrentIndex(index)