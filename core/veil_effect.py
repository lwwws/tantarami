"""
Visual effects for the veil overlay
"""
import time
import numpy as np
import cv2


class VeilEffect:
    """Generates animated veil visual effects"""

    def __init__(self, width, height, scale=0.1):
        self.width = width
        self.height = height
        self.scale = scale
        self.bright_threshold = 0.4

        # Create downscaled resolution for performance
        self.vw = max(50, int(width * scale))
        self.vh = max(50, int(height * scale))

        # Precompute coordinate grids
        y = np.linspace(0, 1, self.vh, dtype=np.float32)[:, None]
        x = np.linspace(0, 1, self.vw, dtype=np.float32)[None, :]
        self.X = np.repeat(x, self.vh, axis=0)
        self.Y = np.repeat(y, self.vw, axis=1)

        # State
        self.t0 = time.time()
        self.last_luma_small = np.zeros((self.vh, self.vw), dtype=np.float32)

    def update_brightness(self, screen_buffer):
        """Update brightness map from screen buffer"""
        small = cv2.resize(
            screen_buffer[:, :, :3],
            (self.vw, self.vh),
            interpolation=cv2.INTER_NEAREST
        )
        self.last_luma_small = small[:, :, 1].astype(np.float32) / 255.0

    def generate_frame(self):
        """Generate next veil animation frame"""
        t = time.time() - self.t0
        s = 0.15  # Animation speed

        # Animated distortion
        dx = 0.03 * np.sin((self.Y * 2.0 + t * s) * 6.28)
        dy = 0.03 * np.cos((self.X * 2.0 - t * s) * 6.28)

        # Layered sine waves
        val = np.sin(((self.X + dx) * 5.0 + (self.Y + dy) * 4.0) * 6.28)
        val += np.cos(((self.X + dx) * 2.0 - (self.Y + dy) * 6.0 + t * s * 0.5) * 6.28) * 0.5
        val = (val + 1.5) / 3.0 * 0.15

        # Brightness-based boost
        bright_boost = np.clip(
            (self.last_luma_small - self.bright_threshold) * 0.8,
            0,
            0.6
        )
        val = val + bright_boost
        np.clip(val, 0, 1, out=val)

        # Convert to uint8 and apply blur
        v_u8 = (val * 255).astype(np.uint8)
        v_u8 = cv2.GaussianBlur(v_u8, (7, 7), 3.0)

        # Create RGB image (grayscale effect)
        rgb = np.ascontiguousarray(np.dstack([v_u8, v_u8, v_u8]))
        return rgb