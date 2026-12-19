#!/usr/bin/env python3
"""Create a virtual environment and install package dependencies."""

import os
import subprocess
import sys
from pathlib import Path

skill_dir = Path(__file__).resolve().parents[1]
venv_dir = skill_dir / ".venv"
venv_python = venv_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

subprocess.run([sys.executable, "-m", "venv", str(venv_dir)], check=True)
subprocess.run([
    str(venv_python),
    "-m",
    "pip",
    "install",
    "--upgrade",
    "pip",
    "-r",
    str(skill_dir / "requirements.txt"),
], check=True)
print(str(venv_python))
