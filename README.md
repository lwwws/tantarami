<p align="center">
  <img src="assets/logo.png" alt="Logo" width="150" />
</p>

# Tantarami

An interactive digital experience where participants navigate their screen through the fragmented, abstract vision of a neural network. By obscuring conventional sight and revealing only CNN activation patterns through a circular aperture, viewers must adapt to a new form of perception – learning to trust uncertainty and build new mental models through exploration.

<div align="center">
  <img src="assets/comparison.gif" alt="Clean vs Model Vision Comparison" width="95%">
  <br>
  <em>Side-by-side comparison: Standard view vs. Neural activation patterns</em>
</div>

## Overview

This project transforms the user's screen into a neural vision interface. A translucent veil obscures normal sight, while a cursor-centered portal reveals the world as interpreted by a convolutional neural network (MobileNetV2). Users must navigate their digital environment using only these abstract feature activations.

## Project Structure

```
tantarami/
├── main.py                 # Application entry point
├── core/                   # Neural processing
│   ├── cnn_worker.py      # Feature extraction
│   └── veil_effect.py     # Visual effects
├── ui/                     # Interface components
│   ├── overlay.py         # Veil overlay
│   ├── control_window.py  # Control panel
│   └── styles.py          # UI theming
└── utils/                  # Platform utilities
    └── windows_api.py     # Windows API integration
```

## Technical Architecture

### Core Components

- **Neural Feature Extraction** (`core/cnn_worker.py`)  
  Real-time MobileNetV2 feature extraction from screen regions, with selectable layer depths (early, middle, late) for different levels of abstraction.

- **Visual Interface** (`ui/overlay.py`)  
  Fullscreen transparent overlay rendering animated veil effects with brightness-reactive patterns and neural vision circle.

- **Control System** (`ui/control_window.py`)  
  Interface for adjusting aperture size, veil opacity, and cycling through neural filter presets.

### Key Features

- Real-time screen processing
- Multiple neural filter presets (early edge detection to late semantic features)
- Adaptive veil responds to screen brightness
- Smooth cross-fade transitions between filters

<div align="center">
  <img src="assets/filters.gif" alt="Clean vs Model Vision Comparison" width="80%">
  <br>
  <em>Showcase of different filters</em>
</div>

## Installation

### System Requirements

- **Platform**: Windows 10/11 for now (uses WinAPI for overlay and cursor tracking)
- **Python**: 3.8+
- **GPU**: CUDA-capable GPU recommended (CPU supported)

### Setup

```bash
# Clone repository
git clone [repository-url]
cd tantarami

# Install PyTorch with CUDA support (recommended)
pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu121

# OR for CPU-only
pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cpu

# Install remaining dependencies
pip install -r requirements.txt

# Run
python main.py
```

## Usage

### Controls

| Key | Action |
|-----|--------|
| `[` / `]` | Navigate between neural filters |
| `` ` `` | Toggle clear sight mode |
| `A` | Toggle auto-cycle mode |
| `ESC` | Quit application |

### Setting Interface

- **Aperture**: Adjust portal size (50-300px)
- **Density**: Control veil opacity (0-100%)
- **Neural Maps**: Select from different layer/channel combinations
- **View Modes**: Toggle auto-cycle mode, clear view

## Author
- Vsevolod Rusanov
