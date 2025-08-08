# gui/style_constants.py

PRIMARY_BG = "#f4f6f8"
ACCENT_COLOR = "#2c3e50"
CARD_BORDER = "#d0d7de"
FONT_FAMILY = "'Segoe UI', 'Inter', sans-serif"

BASE_STYLE = f"""
QWidget {{
    background-color: {PRIMARY_BG};
    font-family: {FONT_FAMILY};
    font-size: 13px;
}}

QTableWidget {{
    background-color: white;
    border: 1px solid {CARD_BORDER};
    border-radius: 8px;
    gridline-color: #e0e0e0;
}}

QHeaderView::section {{
    background-color: {PRIMARY_BG};
    padding: 6px;
    border: none;
    font-weight: bold;
    color: {ACCENT_COLOR};
}}

QPushButton {{
    background-color: {ACCENT_COLOR};
    color: white;
    padding: 10px 16px;
    border-radius: 6px;
    font-weight: 500;
}}

QPushButton:hover {{
    background-color: #1a252f;
}}

QLineEdit {{
    padding: 6px;
    border: 1px solid #ccc;
    border-radius: 6px;
    background-color: white;
}}
"""