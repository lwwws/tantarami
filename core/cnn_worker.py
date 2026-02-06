"""
CNN Worker - Handles neural network feature extraction
"""
import time
import threading
import numpy as np
import cv2
import mss
import torch
import torchvision
from torchvision.models.feature_extraction import create_feature_extractor
from PyQt5 import QtCore


class CNNWorker(QtCore.QObject):
    """Worker that extracts CNN features from screen patches"""

    image_ready = QtCore.pyqtSignal(object)

    def __init__(self, mon_all: dict):
        super().__init__()
        self.mon_all = mon_all
        self.patch_size = 160
        self.vis_scale = 2
        self._stop = False
        self.lock = threading.Lock()

        # Optimize PyTorch for single-threaded operation
        try:
            torch.set_num_threads(1)
        except Exception:
            pass

        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        # Load MobileNetV2 feature extractor
        weights = torchvision.models.MobileNet_V2_Weights.DEFAULT
        model = torchvision.models.mobilenet_v2(weights=weights).features.eval()
        self.extractor = create_feature_extractor(
            model,
            return_nodes={"3": "l3", "6": "l6", "13": "l13"},
        ).to(self.device).eval()

        # ImageNet normalization parameters
        self.mean = torch.tensor([0.485, 0.456, 0.406], device=self.device).view(1, 3, 1, 1)
        self.std = torch.tensor([0.229, 0.224, 0.225], device=self.device).view(1, 3, 1, 1)

        # Feature visualization presets (layer, channels, description)
        self.presets = [
            ("l3", (0, 1, 2), "(EARLY) L3-0-1-2"),
            ("l3", (14, 16, 18), "(EARLY) L3-14-16-18"),
            ("l3", (5, 5, 5), "(EARLY) L3-5-5-5"),
            ("l6", (3, 4, 5), "(MIDDLE) L6-3-4-5"),
            ("l6", (25, 27, 29), "(MIDDLE) L6-25-27-29"),
            ("l6", (50, 55, 60), "(MIDDLE) L6-50-55-60"),
            ("l13", (7, 8, 9), "(LATE) L13-7-8-9"),
            ("l13", (30, 32, 34), "(LATE) L13-30-32-34"),
            ("l13", (60, 70, 80), "(LATE) L13-60-70-80"),
            ("l13", (15, 25, 35), "(LATE) L13-15-25-35"),
        ]
        self.preset_idx = 0

    def set_patch_size(self, size):
        """Set the size of the screen patch to process"""
        with self.lock:
            self.patch_size = int(size) // 2 * 2

    def set_preset(self, idx):
        """Set the current feature visualization preset"""
        with self.lock:
            self.preset_idx = idx % len(self.presets)

    def get_preset_info(self):
        """Get current preset information"""
        with self.lock:
            return self.presets[self.preset_idx], self.preset_idx

    def stop(self):
        """Stop the worker thread"""
        self._stop = True

    def _process_feature_map(self, feature_map):
        """Normalize and convert feature map to RGB"""

        def proc(x):
            x = (x - x.mean()) / (x.std() + 1e-5)
            return ((torch.clamp(x, -2, 2) + 2) / 4 * 255).byte().numpy()

        return proc(feature_map)

    def run(self, get_cursor_fn):
        """Main worker loop - processes screen patches and extracts features"""
        with mss.mss() as sct:
            while not self._stop:
                t0 = time.time()

                # Get current patch size
                with self.lock:
                    ps = self.patch_size

                # Get cursor position
                cx, cy = get_cursor_fn()
                vl, vt = self.mon_all["left"], self.mon_all["top"]
                half = ps // 2

                # Calculate screen grab region
                gl = max(vl, int(cx - half))
                gt = max(vt, int(cy - half))
                w = min(vl + self.mon_all["width"], int(cx - half) + ps) - gl
                h = min(vt + self.mon_all["height"], int(cy - half) + ps) - gt

                if w > 0 and h > 0:
                    # Grab screen region
                    img = np.array(sct.grab({
                        "left": gl, "top": gt, "width": w, "height": h
                    }))
                    img_rgb = img[:, :, :3][:, :, ::-1]

                    # Create full patch with proper positioning
                    full_patch = np.zeros((ps, ps, 3), dtype=np.uint8)
                    y_offset = gt - (int(cy - half))
                    x_offset = gl - (int(cx - half))
                    full_patch[y_offset:y_offset + h, x_offset:x_offset + w] = img_rgb

                    # Prepare input tensor
                    inp = torch.from_numpy(full_patch).permute(2, 0, 1).float()
                    inp = inp.unsqueeze(0).to(self.device) / 255.0
                    inp = (inp - self.mean) / self.std

                    # Extract features
                    with torch.inference_mode():
                        feats = self.extractor(inp)

                    # Get current preset
                    with self.lock:
                        layer, chans, _ = self.presets[self.preset_idx]

                    # Process feature map
                    fm = feats[layer][0].detach().cpu()
                    c0, c1, c2 = chans
                    d, _, _ = fm.shape

                    # Create RGB visualization
                    rgb_out = np.dstack([
                        self._process_feature_map(fm[min(d - 1, c0)]),
                        self._process_feature_map(fm[min(d - 1, c1)]),
                        self._process_feature_map(fm[min(d - 1, c2)]),
                    ])

                    # Upscale to display size
                    final = cv2.resize(
                        rgb_out,
                        (ps * self.vis_scale, ps * self.vis_scale),
                        interpolation=cv2.INTER_NEAREST,
                    )

                    self.image_ready.emit(final)

                # Maintain ~25 FPS
                time.sleep(max(0, 0.04 - (time.time() - t0)))