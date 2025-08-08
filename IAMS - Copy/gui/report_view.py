from PyQt5.QtWidgets import (
    QLabel, QComboBox, QPushButton, QTextEdit
)
from gui.base_view import BaseView
from core.report_logic import ReportLogic

class ReportView(BaseView):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Monthly Report")
        self.report_logic = ReportLogic()
        self.init_ui()

    def init_ui(self):
        # ─── Month Selector ───────────────────────────
        month_label = QLabel("Select Month")
        month_label.setStyleSheet("font-size: 14px; font-weight: 500; color: #2c3e50;")
        self.month_selector = QComboBox()
        self.month_selector.addItems([
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ])
        self.layout.addWidget(month_label)
        self.layout.addWidget(self.month_selector)

        # ─── Year Selector ────────────────────────────
        year_label = QLabel("Select Year")
        year_label.setStyleSheet("font-size: 14px; font-weight: 500; color: #2c3e50;")
        self.year_selector = QComboBox()
        self.year_selector.addItems([str(y) for y in range(2023, 2026)])
        self.layout.addWidget(year_label)
        self.layout.addWidget(self.year_selector)

        # ─── Report Display ───────────────────────────
        self.report_area = QTextEdit()
        self.report_area.setReadOnly(True)
        self.report_area.setStyleSheet("""
            QTextEdit {
                background-color: white;
                border: 1px solid #d0d7de;
                border-radius: 8px;
                padding: 12px;
                font-family: 'Segoe UI', 'Inter', sans-serif;
                font-size: 13px;
                color: #2c3e50;
            }
        """)
        self.layout.addWidget(self.report_area)

        # ─── Generate Button ──────────────────────────
        self.generate_btn = QPushButton("Generate Report")
        self.generate_btn.clicked.connect(self.generate_report)
        self.layout.addWidget(self.generate_btn)

    def generate_report(self):
        month = self.month_selector.currentIndex() + 1
        year = int(self.year_selector.currentText())
        summary = self.report_logic.get_monthly_summary(year, month)

        report_text = f"<b>📅 Report for {self.month_selector.currentText()} {year}</b><br><br>"
        report_text += f"🛒 <b>Purchases:</b> NPR {summary['purchases']:.2f}<br>"
        report_text += f"💰 <b>Sales:</b>     NPR {summary['sales']:.2f}<br>"
        report_text += f"📈 <b>Revenue:</b>   NPR {summary['revenue']:.2f}<br>"
        report_text += f"📉 <b>COGS:</b>      NPR {summary['cogs']:.2f}<br>"
        report_text += f"📊 <b>Profit:</b>    NPR {summary['profit']:.2f}<br><br>"

        report_text += "<b>🏆 Top Vendors:</b><br>"
        for name, count in summary["top_vendors"]:
            report_text += f"&nbsp;&nbsp;• {name}: {count} purchases<br>"

        report_text += "<br><b>🧑‍💼 Top Customers:</b><br>"
        for name, count in summary["top_customers"]:
            report_text += f"&nbsp;&nbsp;• {name}: {count} sales<br>"

        self.report_area.setHtml(report_text)