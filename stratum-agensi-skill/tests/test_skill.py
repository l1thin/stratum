import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw


SKILL_DIR = Path(__file__).resolve().parents[1]
MAIN = SKILL_DIR / "scripts" / "main.py"


def run_cli(*args):
    return subprocess.run(
        [sys.executable, str(MAIN), *map(str, args)],
        capture_output=True,
        text=True,
        check=False,
    )


def test_valid_png(tmp_path):
    input_path = tmp_path / "valid image.png"
    output_path = tmp_path / "output with spaces"
    image = Image.new("RGBA", (200, 200), (255, 255, 255, 255))
    draw = ImageDraw.Draw(image)
    draw.ellipse((30, 30, 170, 170), fill=(180, 40, 40, 255))
    image.save(input_path)

    result = run_cli("--input", input_path, "--output", output_path, "--no-ocr")
    assert result.returncode == 0, result.stdout + result.stderr
    payload = json.loads(result.stdout)
    assert payload["success"] is True
    assert (output_path / "original.png").is_file()
    assert (output_path / "result.psd").is_file()


def test_missing_input(tmp_path):
    result = run_cli(
        "--input",
        tmp_path / "missing.png",
        "--output",
        tmp_path / "output",
    )
    assert result.returncode == 2
    assert json.loads(result.stdout)["error"]["code"] == "INPUT_MISSING"
