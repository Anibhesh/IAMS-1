# gui/base_view.py
from PyQt5.QtWidgets import QWidget, QVBoxLayout
from .style_constants import BASE_STYLE

class BaseView(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet(BASE_STYLE)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(40, 30, 40, 30)
        self.layout.setSpacing(20)