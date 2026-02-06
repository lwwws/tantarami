"""
Control Window - Main UI for controlling the neural veil
"""
import sys
from PyQt5 import QtCore, QtWidgets

from ui.styles import CMD_STYLE
from utils.windows_api import setup_window_exclusion


class ControlWindow(QtWidgets.QMainWindow):
    """Main control interface for Neural Veil"""

    # Signals for keyboard shortcuts
    sig_toggle_clear = QtCore.pyqtSignal()
    sig_next_filter = QtCore.pyqtSignal()
    sig_prev_filter = QtCore.pyqtSignal()
    sig_quit = QtCore.pyqtSignal()

    def __init__(self, overlay, worker, mini):
        super().__init__()
        self.overlay = overlay
        self.worker = worker
        self.mini = mini

        # Window setup
        self.setWindowFlags(
            QtCore.Qt.FramelessWindowHint |
            QtCore.Qt.WindowStaysOnTopHint
        )
        self.setWindowTitle("NEURAL_VEIL_CMD")
        self.resize(380, 550)
        self.setStyleSheet(CMD_STYLE)

        # Windows-specific setup
        if sys.platform == "win32":
            hwnd = int(self.winId())
            setup_window_exclusion(hwnd)

        # Connect signals
        self.sig_quit.connect(self.close_app)
        self.sig_toggle_clear.connect(lambda: self.btn_clear.click())
        self.sig_next_filter.connect(self.next_filter)
        self.sig_prev_filter.connect(self.prev_filter)

        # Build UI
        self._build_ui()

        # Auto-cycle timer
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.auto_step)
        self.timer.setInterval(2500)

        # Z-order enforcement
        self.z_timer = QtCore.QTimer(self)
        self.z_timer.timeout.connect(self.enforce_z_order)
        self.z_timer.start(1000)

        # Set initial filter
        self.lst.setCurrentRow(0)

    def _build_ui(self):
        """Build the control interface"""
        widget = QtWidgets.QWidget()
        self.setCentralWidget(widget)
        layout = QtWidgets.QVBoxLayout(widget)

        # Title bar
        self._add_title_bar(layout)

        # Status label
        self.lbl_stat = QtWidgets.QLabel("STATUS: READY")
        self.lbl_stat.setObjectName("Status")
        layout.addWidget(self.lbl_stat)

        # Optics group (visual parameters)
        self._add_optics_group(layout)

        # Neural maps group (filter selection)
        self._add_neural_maps_group(layout)

        # Help text
        layout.addWidget(
            QtWidgets.QLabel("KEYS: [ ] = NAV | ` = CLEAR | ESC = QUIT")
        )

    def _add_title_bar(self, layout):
        """Add custom title bar with minimize button"""
        h_layout = QtWidgets.QHBoxLayout()
        h_layout.addWidget(QtWidgets.QLabel(">> SYSTEM_OVERRIDE"))
        h_layout.addStretch()

        btn_minimize = QtWidgets.QPushButton("_")
        btn_minimize.setFixedSize(30, 30)
        btn_minimize.clicked.connect(self.minimize)
        h_layout.addWidget(btn_minimize)

        layout.addLayout(h_layout)

    def _add_optics_group(self, layout):
        """Add optics control group"""
        group = QtWidgets.QGroupBox("OPTICS")
        group_layout = QtWidgets.QVBoxLayout()

        self.s_rad = self._create_slider(
            group_layout, "APERTURE", 80, 50, 300, self.update_radius
        )
        self.s_op = self._create_slider(
            group_layout, "DENSITY", 85, 0, 100, self.update_opacity
        )

        group.setLayout(group_layout)
        layout.addWidget(group)

    def _add_neural_maps_group(self, layout):
        """Add neural maps selection group"""
        group = QtWidgets.QGroupBox("NEURAL_MAPS")
        group_layout = QtWidgets.QVBoxLayout()

        # Filter list
        self.lst = QtWidgets.QListWidget()
        for i, preset in enumerate(self.worker.presets):
            self.lst.addItem(f"[{i:02}] {preset[2]}")
        self.lst.currentRowChanged.connect(self.set_filter)
        group_layout.addWidget(self.lst)

        # Control buttons
        buttons_layout = QtWidgets.QHBoxLayout()

        self.btn_auto = QtWidgets.QPushButton("AUTO_CYCLE [A]")
        self.btn_auto.setCheckable(True)
        self.btn_auto.clicked.connect(self.toggle_auto)

        self.btn_clear = QtWidgets.QPushButton("CLEAR_SIGHT [`]")
        self.btn_clear.setCheckable(True)
        self.btn_clear.clicked.connect(self.toggle_clear)

        buttons_layout.addWidget(self.btn_auto)
        buttons_layout.addWidget(self.btn_clear)
        group_layout.addLayout(buttons_layout)

        group.setLayout(group_layout)
        layout.addWidget(group)

    def _create_slider(self, layout, name, value, min_val, max_val, callback):
        """Create a labeled slider"""
        label = QtWidgets.QLabel(f"{name}: {value}")
        layout.addWidget(label)

        slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        slider.setRange(min_val, max_val)
        slider.setValue(value)
        slider.valueChanged.connect(
            lambda v: (label.setText(f"{name}: {v}"), callback(v))
        )
        layout.addWidget(slider)

        return slider

    def enforce_z_order(self):
        """Ensure windows stay on top in correct order"""
        self.overlay.raise_()
        self.mini.raise_()
        if not self.isHidden():
            self.raise_()

    def update_radius(self, value):
        """Update cursor radius and patch size"""
        self.overlay.cursor_radius = value
        self.worker.set_patch_size(value * 2)
        self.update_status()

    def update_opacity(self, value):
        """Update veil opacity"""
        self.overlay.opacity = value / 100.0
        self.overlay.update()

    def set_filter(self, row):
        """Set active neural filter"""
        if row >= 0:
            self.overlay.trigger_transition()
            self.worker.set_preset(row)
            self.update_status()

    def next_filter(self):
        """Switch to next filter"""
        current = self.lst.currentRow()
        self.lst.setCurrentRow((current + 1) % self.lst.count())

    def prev_filter(self):
        """Switch to previous filter"""
        current = self.lst.currentRow()
        self.lst.setCurrentRow((current - 1) % self.lst.count())

    def toggle_auto(self):
        """Toggle auto-cycle mode"""
        if self.btn_auto.isChecked():
            self.timer.start()
        else:
            self.timer.stop()

    def toggle_clear(self):
        """Toggle clear sight mode"""
        self.overlay.clear_mode = self.btn_clear.isChecked()
        self.overlay.update()

    def auto_step(self):
        """Auto-cycle to next filter"""
        self.next_filter()

    def update_status(self):
        """Update status display"""
        preset, _ = self.worker.get_preset_info()
        text = f"ACTIVE: {preset[2]} | SIZE: {self.s_rad.value() * 2}px"
        self.lbl_stat.setText(text)
        self.overlay.update_status(text)

    def minimize(self):
        """Minimize to mini button"""
        self.hide()
        self.mini.show()

    def close_app(self):
        """Clean shutdown"""
        self.worker.stop()
        QtWidgets.QApplication.quit()