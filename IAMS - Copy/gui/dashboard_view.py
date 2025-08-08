from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt

class DashboardView(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(30)

        # ─── Stats Cards ─────────────────────────────
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(25)
        for title, value in [
            ("Total Sales Today", "₹2,45,680"),
            ("Items in Stock", "1,245"),
            ("Pending Orders", "28"),
            ("Expiring Soon", "15")
        ]:
            card = self.create_stat_card(title, value)
            stats_layout.addWidget(card)
        layout.addLayout(stats_layout)

        # ─── Quick Actions ───────────────────────────
        actions_frame = self.create_section("Quick Actions", [
            ("New Sale", "#dbeafe"),
            ("Add Item", "#dcfce7"),
            ("Create PO", "#ede9fe"),
            ("Customer Payment", "#fff7ed")
        ])
        layout.addWidget(actions_frame)

    def create_stat_card(self, title, value):
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #f9f9f9;
                border: 1px solid #e0e0e0;
                border-radius: 10px;
                padding: 20px;
            }
        """)
        frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        layout = QVBoxLayout(frame)
        layout.setSpacing(8)

        label = QLabel(title)
        label.setStyleSheet("color: #666; font-size: 14px; font-family: 'Segoe UI';")
        layout.addWidget(label)

        value_label = QLabel(value)
        value_label.setStyleSheet("font-size: 28px; font-weight: 600; color: #2c3e50; font-family: 'Segoe UI';")
        layout.addWidget(value_label)

        return frame

    def create_section(self, title, items):
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #f9f9f9;
                border: 1px solid #e0e0e0;
                border-radius: 10px;
                padding: 20px;
            }
        """)
        layout = QVBoxLayout(frame)
        layout.setSpacing(16)

        header = QLabel(title)
        header.setStyleSheet("font-size: 18px; font-weight: 600; color: #2c3e50; font-family: 'Segoe UI';")
        layout.addWidget(header)

        for label, bg_color in items:
            btn = QPushButton(label)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {bg_color};
                    color: #2c3e50;
                    padding: 10px 18px;
                    border-radius: 6px;
                    font-weight: 500;
                    font-family: 'Segoe UI';
                    border: 1px solid #ddd;
                }}
                QPushButton:hover {{
                    background-color: #e5e7eb;
                }}
            """)
            layout.addWidget(btn)

        return frame