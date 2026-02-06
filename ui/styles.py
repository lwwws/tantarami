"""
UI styling constants
"""

CMD_STYLE = """
    QWidget { 
        background-color: #0c0c0c; 
        color: #ccc; 
        font-family: 'Consolas', monospace; 
        font-size: 14px; 
    }
    QGroupBox { 
        border: 2px solid #333; 
        margin-top: 20px; 
        font-weight: bold; 
    }
    QGroupBox::title { 
        subcontrol-origin: margin; 
        subcontrol-position: top center; 
        padding: 0 10px; 
        color: #00ff41; 
    }
    QPushButton { 
        border: 1px solid #444; 
        background: #111; 
        padding: 8px; 
        color: #00ff41; 
    }
    QPushButton:hover { 
        background: #222; 
        border: 1px solid #00ff41; 
    }
    QPushButton:checked { 
        background: #004411; 
        border: 1px solid #00ff41; 
    }
    QListWidget { 
        border: 1px solid #333; 
        color: #eee; 
        outline: 0; 
    }
    QListWidget::item:selected { 
        background: #004411; 
        color: #fff; 
    }
    QLabel#Status { 
        color: #00ff41; 
        font-weight: bold; 
        border: 1px dashed #333; 
        padding: 4px; 
    }
"""