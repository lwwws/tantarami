"""
Windows API utilities for cursor tracking and window management
"""
import ctypes
from ctypes import windll

# Windows API constants
GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
WDA_EXCLUDEFROMCAPTURE = 0x00000011


class POINT(ctypes.Structure):
    """Windows POINT structure for cursor position"""
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


def get_cursor_pos_win():
    """Get cursor position using Windows API (thread-safe)"""
    pt = POINT()
    windll.user32.GetCursorPos(ctypes.byref(pt))
    return pt.x, pt.y


def setup_window_exclusion(hwnd):
    """Configure window to be excluded from screen capture"""
    windll.user32.SetWindowDisplayAffinity(hwnd, WDA_EXCLUDEFROMCAPTURE)


def make_window_transparent(hwnd):
    """Make window click-through transparent"""
    style = windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
    windll.user32.SetWindowLongW(
        hwnd, GWL_EXSTYLE, style | WS_EX_LAYERED | WS_EX_TRANSPARENT
    )