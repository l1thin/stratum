#!/usr/bin/env python3
"""Check runtime dependencies for the standalone skill."""

import importlib.util
import json

REQUIRED = {"Pillow": "PIL", "OpenCV": "cv2", "NumPy": "numpy", "psd-tools": "psd_tools"}
OPTIONAL = {"rembg": "rembg", "PyTesseract": "pytesseract", "EasyOCR": "easyocr"}

required_status = {name: bool(importlib.util.find_spec(module)) for name, module in REQUIRED.items()}
optional_status = {name: bool(importlib.util.find_spec(module)) for name, module in OPTIONAL.items()}
success = all(required_status.values())
print(json.dumps({
    "success": success,
    "required": required_status,
    "optional": optional_status,
    "exit_code_meaning": "0=ready, 1=missing required dependency",
}, indent=2))
raise SystemExit(0 if success else 1)
