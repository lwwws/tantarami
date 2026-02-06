"""
Tantarami Kisses - Neural Vision Overlay
Main entry point
"""
import sys
import threading
from PyQt5 import QtWidgets, QtCore
from pynput import keyboard

from ui.overlay import VeilOverlay
from ui.control_window import ControlWindow
from ui.mini_button import MiniButton
from core.cnn_worker import CNNWorker
from utils.windows_api import get_cursor_pos_win


def setup_keyboard_listener(ctrl):
    """Setup global keyboard listener for hotkeys"""

    def on_press(key):
        try:
            if key == keyboard.Key.esc:
                ctrl.sig_quit.emit()
            elif hasattr(key, "char"):
                k = key.char
                if k == "`":
                    ctrl.sig_toggle_clear.emit()
                elif k == "a":
                    QtCore.QMetaObject.invokeMethod(
                        ctrl.btn_auto, "click", QtCore.Qt.QueuedConnection
                    )
                elif k == "]":
                    ctrl.sig_next_filter.emit()
                elif k == "[":
                    ctrl.sig_prev_filter.emit()
        except Exception:
            pass

    with keyboard.Listener(on_press=on_press) as listener:
        listener.join()


def main():
    app = QtWidgets.QApplication(sys.argv)

    # Create overlay and worker
    overlay = VeilOverlay()
    worker = CNNWorker(overlay.mon)
    worker.image_ready.connect(overlay.set_cnn_image)

    # Start worker thread with Windows API cursor
    worker_thread = threading.Thread(
        target=worker.run,
        args=(get_cursor_pos_win,),
        daemon=True
    )
    worker_thread.start()

    # Create UI components
    mini = MiniButton()
    ctrl = ControlWindow(overlay, worker, mini)
    mini.clicked.connect(lambda: (mini.hide(), ctrl.showNormal()))

    # Show windows
    ctrl.show()
    overlay.show()

    # Start keyboard listener
    keyboard_thread = threading.Thread(
        target=setup_keyboard_listener,
        args=(ctrl,),
        daemon=True
    )
    keyboard_thread.start()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()