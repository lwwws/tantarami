"""
Mini Button - Minimized control interface
"""
import sys
from PyQt5 import QtCore, QtWidgets

from utils.windows_api import setup_window_exclusion


class MiniButton(QtWidgets.QWidget):
    """Minimized button to restore control window"""

    clicked = QtCore.pyqtSignal()

    def __init__(self):
        super().__init__()

        self.setWindowFlags(
            QtCore.Qt.FramelessWindowHint |
            QtCore.Qt.WindowStaysOnTopHint |
            QtCore.Qt.Tool
        )
        self.setGeometry(20, 20, 40, 40)
        self.setStyleSheet(
            "background:black; "
            "border:1px solid #00ff41; "
            "color:#00ff41; "
            "font-weight:bold;"
        )

        # Windows-specific setup
        if sys.platform == "win32":
            hwnd = int(self.winId())
            setup_window_exclusion(hwnd)

        # Simple label layout
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        label = QtWidgets.QLabel("[+]")
        label.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(label)

    def mousePressEvent(self, event):
        """Emit clicked signal on mouse press"""
        self.clicked.emit()