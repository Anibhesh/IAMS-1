# gui/style.py

def get_style_sheet():
    """
    Returns a QSS string for a modern, minimal light theme.
    """
    return """
    /* General Styles */
    QWidget {
        background-color: #f0f0f0; /* Light gray background */
        color: #333333; /* Dark gray text */
        font-family: Arial, sans-serif;
        font-size: 14px;
    }

    /* Main Window */
    QMainWindow {
        background-color: #f0f0f0;
    }
    
    /* Navigation Bar */
    QWidget#navButtonWidget {
        background-color: #e0e0e0;
        border-bottom: 1px solid #d0d0d0;
    }

    /* Navigation Buttons */
    QPushButton#navButton {
        background-color: #e0e0e0;
        border: none;
        border-radius: 0;
        padding: 10px 20px;
        text-align: center;
        color: #555555;
    }
    
    QPushButton#navButton:hover {
        background-color: #d0d0d0;
    }

    QPushButton#navButton:pressed {
        background-color: #c0c0c0;
    }

    /* Active navigation button styling */
    QPushButton#navButton.active_nav_button {
        background-color: #0078d7; /* A minimal blue accent */
        color: #ffffff;
        border-bottom: 2px solid #005a9e;
    }

    /* Tab Widget Styling (for the Accounting view) */
    QTabWidget::pane {
        border: 1px solid #d0d0d0;
        background-color: #ffffff;
    }
    
    QTabBar::tab {
        background: #e0e0e0;
        border: 1px solid #d0d0d0;
        border-bottom-color: #d0d0d0;
        border-top-left-radius: 4px;
        border-top-right-radius: 4px;
        padding: 8px 16px;
    }

    QTabBar::tab:selected {
        background: #ffffff;
        border-bottom: 2px solid #0078d7;
    }

    /* Table Widget Styling */
    QTableWidget {
        background-color: #ffffff;
        border: 1px solid #d0d0d0;
        gridline-color: #e0e0e0;
        border-radius: 4px;
    }

    QHeaderView::section {
        background-color: #f0f0f0;
        border: 1px solid #d0d0d0;
        padding: 4px;
    }
    
    /* Input Fields */
    QLineEdit, QTextEdit {
        background-color: #ffffff;
        border: 1px solid #d0d0d0;
        border-radius: 4px;
        padding: 5px;
    }
    
    QLineEdit:focus, QTextEdit:focus {
        border-color: #0078d7;
    }
    """
