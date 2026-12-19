# Installation

## Windows

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe scripts\check_dependencies.py
```

Install Tesseract OCR separately if command-line OCR is wanted. Add `tesseract.exe` to `PATH`.

## Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
sudo apt-get install tesseract-ocr  # optional OCR
.venv/bin/python scripts/check_dependencies.py
```

## macOS

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
brew install tesseract  # optional OCR
.venv/bin/python scripts/check_dependencies.py
```
