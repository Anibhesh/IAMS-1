import sys
import logging

from PyQt5.QtWidgets import QApplication
from database.db_manager import DatabaseManager
from gui.main_window import MainWindow


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("iams.log"),
        logging.StreamHandler()
    ]
)

def main():
    """Main function to initialize the application."""
    db_manager = DatabaseManager()
    db_manager.initialize_database()

    app = QApplication(sys.argv)

    app.setStyleSheet("""
        QMainWindow {
            background-color: #f0f0f0;
        }
        QPushButton {
            background-color: #007bff;
            color: white;
            border-radius: 5px;
            padding: 10px;
        }
        QPushButton:hover {
            background-color: #0056b3;
        }
    """)

    main_window = MainWindow()
    main_window.show()

    sys.exit(app.exec_())

if __name__ == '__main__':
    app = QApplication([])
    window = MainWindow()
    window.show()
    app.exec_()
