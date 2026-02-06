"""
Veil Overlay - Fullscreen transparent overlay with neural vision
"""
import sys
import time
import numpy as np
import mss
from PyQt5 import QtCore, QtGui, QtWidgets

from core.veil_effect import VeilEffect
from utils.windows_api import setup_window_exclusion, make_window_transparent


class VeilOverlay(QtWidgets.QWidget):
    """Fullscreen overlay showing veil effect with neural vision portal"""

    def __init__(self):
        super().__init__()

        # Window setup
        self.setWindowFlags(
            QtCore.Qt.FramelessWindowHint |
            QtCore.Qt.WindowStaysOnTopHint |
            QtCore.Qt.Tool
        )
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)
        self.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents, True)

        # Windows-specific setup
        if sys.platform == "win32":
            hwnd = int(self.winId())
            setup_window_exclusion(hwnd)
            make_window_transparent(hwnd)

        # Screen setup
        self.sct = mss.mss()
        self.mon = self.sct.monitors[0]
        self.setGeometry(
            self.mon["left"],
            self.mon["top"],
            self.mon["width"],
            self.mon["height"]
        )

        # Visual parameters
        self.cursor_radius = 80
        self.opacity = 0.85
        self.clear_mode = False
        self.status_text = "INIT..."

        # Veil effect generator
        self.veil_effect = VeilEffect(self.width(), self.height())

        # Image buffers (keep alive for QImage)
        self.veil_qimg = None
        self.cnn_qimg = None
        self._cnn_buf = None
        self._veil_buf = None

        # Transition animation state
        self.transitioning = False
        self.trans_start = 0
        self.trans_dur = 0.5
        self.snapshot = None

        # Update control
        self._grab_counter = 0
        self._grab_every = 10  # ~300ms between screen grabs

        # Start update timer
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(30)

    def update_status(self, text):
        """Update status text display"""
        self.status_text = text
        self.update()

    def trigger_transition(self):
        """Start transition animation when filter changes"""
        if self.cnn_qimg:
            self.snapshot = self.cnn_qimg.copy()
            self.transitioning = True
            self.trans_start = time.time()

    def set_cnn_image(self, rgb_array):
        """Set the neural network visualization image"""
        # Keep buffer alive (QImage doesn't own memory)
        self._cnn_buf = np.ascontiguousarray(rgb_array)
        h, w, _ = self._cnn_buf.shape
        self.cnn_qimg = QtGui.QImage(
            self._cnn_buf.data, w, h, 3 * w, QtGui.QImage.Format_RGB888
        )

    def tick(self):
        """Update loop for veil animation and screen capture"""
        # Periodic screen grab (not every frame for performance)
        self._grab_counter += 1
        if self._grab_counter >= self._grab_every:
            self._grab_counter = 0
            try:
                screen = np.array(self.sct.grab(self.mon))
                self.veil_effect.update_brightness(screen)
            except Exception:
                pass  # Keep running even if grab fails

        # Generate veil frame
        rgb = self.veil_effect.generate_frame()
        self._veil_buf = rgb  # Keep alive
        h, w, _ = rgb.shape
        self.veil_qimg = QtGui.QImage(
            self._veil_buf.data, w, h, 3 * w, QtGui.QImage.Format_RGB888
        )

        self.update()

    def paintEvent(self, event):
        """Draw the overlay"""
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.Antialiasing)

        # Draw veil background
        p.setOpacity(self.opacity)
        if self.veil_qimg:
            p.drawImage(self.rect(), self.veil_qimg)
        p.setOpacity(1.0)

        # Draw status text
        self._draw_status_text(p)

        # Get cursor position
        pos = QtGui.QCursor.pos()
        cx = pos.x() - self.x()
        cy = pos.y() - self.y()
        r = self.cursor_radius

        if self.clear_mode:
            # Clear mode: cut hole in veil
            self._draw_clear_mode(p, cx, cy, r)
        else:
            # Normal mode: show neural vision in portal
            self._draw_neural_portal(p, cx, cy, r)

        p.end()

    def _draw_status_text(self, painter):
        """Draw status text with outline"""
        painter.setFont(QtGui.QFont("Consolas", 10, QtGui.QFont.Bold))
        st_x, st_y = 75, 40

        # Outline
        painter.setPen(QtGui.QColor(0, 0, 0))
        for ox, oy in [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 2)]:
            painter.drawText(st_x + ox, st_y + oy, self.status_text)

        # Main text
        painter.setPen(QtGui.QColor("#00ff41"))
        painter.drawText(st_x, st_y, self.status_text)

    def _draw_clear_mode(self, painter, cx, cy, r):
        """Draw clear vision mode (cut hole in veil)"""
        painter.setCompositionMode(QtGui.QPainter.CompositionMode_DestinationOut)
        painter.setBrush(QtGui.QColor(0, 0, 0, 255))
        painter.setPen(QtCore.Qt.NoPen)
        painter.drawEllipse(QtCore.QPointF(cx, cy), r, r)

    def _draw_neural_portal(self, painter, cx, cy, r):
        """Draw neural vision portal"""
        # Create circular clip path
        path = QtGui.QPainterPath()
        path.addEllipse(QtCore.QPointF(cx, cy), r, r)
        painter.setClipPath(path)

        target = QtCore.QRectF(cx - r, cy - r, 2 * r, 2 * r)

        # Handle transition animation
        alpha = 1.0
        if self.transitioning:
            dt = time.time() - self.trans_start
            if dt < self.trans_dur:
                alpha = dt / self.trans_dur
                if self.snapshot:
                    painter.drawImage(target, self.snapshot)
            else:
                self.transitioning = False
                self.snapshot = None

        # Draw current CNN visualization
        if self.cnn_qimg:
            painter.setOpacity(alpha)
            painter.drawImage(target, self.cnn_qimg)

        painter.setOpacity(1.0)
        painter.setClipping(False)
        painter.setCompositionMode(QtGui.QPainter.CompositionMode_SourceOver)

        # Draw vignette gradient
        grad = QtGui.QRadialGradient(cx, cy, r)
        grad.setColorAt(0.75, QtGui.QColor(0, 0, 0, 0))
        grad.setColorAt(1.0, QtGui.QColor(0, 0, 0, 255))
        painter.setBrush(grad)
        painter.setPen(QtCore.Qt.NoPen)
        painter.drawEllipse(target)

        # Draw border
        painter.setBrush(QtCore.Qt.NoBrush)
        painter.setPen(QtGui.QPen(QtGui.QColor("#00ff41"), 2))
        painter.drawEllipse(QtCore.QPointF(cx, cy), r + 1, r + 1)