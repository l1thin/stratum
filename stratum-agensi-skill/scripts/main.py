#!/usr/bin/env python3
"""CLI entry point for the standalone Stratum image layer skill."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

try:
    from processing import (
        create_thumbnail,
        detect_objects,
        detect_text,
        generate_psd,
        segment_background,
    )
except ImportError:
    from scripts.processing import (
        create_thumbnail,
        detect_objects,
        detect_text,
        generate_psd,
        segment_background,
    )


SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract Stratum image layers locally")
    parser.add_argument("--input", "-i", required=False, help="Input JPG, PNG, or WebP file")
    parser.add_argument("--output", "-o", required=False, help="Destination directory")
    parser.add_argument("--max-dimension", type=int, default=2048, help="Maximum image width or height")
    parser.add_argument("--min-object-area", type=int, default=1000, help="Minimum contour area in pixels")
    parser.add_argument("--no-ocr", action="store_true", help="Skip text/OCR detection")
    parser.add_argument("--no-psd", action="store_true", help="Skip PSD export")
    parser.add_argument("--overwrite", action="store_true", help="Allow existing files to be replaced")
    parser.add_argument("--check-dependencies", action="store_true", help="Verify dependencies and exit")
    return parser.parse_args(argv)


def json_error(code: str, message: str, exit_code: int = 2) -> int:
    print(json.dumps({"success": False, "error": {"code": code, "message": message}}, ensure_ascii=False))
    return exit_code


def check_dependencies() -> dict:
    import importlib.util

    modules = {
        "Pillow": "PIL",
        "OpenCV": "cv2",
        "NumPy": "numpy",
        "psd-tools": "psd_tools",
        "rembg": "rembg",
        "PyTesseract": "pytesseract",
        "EasyOCR": "easyocr",
    }
    return {name: bool(importlib.util.find_spec(module)) for name, module in modules.items()}


def safe_output_dir(path: Path, overwrite: bool) -> tuple[bool, str]:
    if path.exists() and any(path.iterdir()) and not overwrite:
        return False, "Output directory is not empty; use --overwrite to replace package-generated files"
    path.mkdir(parents=True, exist_ok=True)
    return True, ""


def process(args: argparse.Namespace) -> int:
    input_path = Path(args.input).expanduser().resolve()
    output_dir = Path(args.output).expanduser().resolve()

    if input_path == output_dir or input_path.is_relative_to(output_dir):
        return json_error("UNSAFE_OUTPUT", "Output directory cannot contain or be the input file")
    if not input_path.is_file():
        return json_error("INPUT_MISSING", f"Input file not found: {input_path}", 2)
    if input_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        return json_error("UNSUPPORTED_FORMAT", "Supported formats: JPG, PNG, and WebP", 2)
    if input_path.stat().st_size > 20 * 1024 * 1024:
        return json_error("INPUT_TOO_LARGE", "Input image exceeds the 20 MB limit", 2)

    ok, reason = safe_output_dir(output_dir, args.overwrite)
    if not ok:
        return json_error("OUTPUT_EXISTS", reason, 3)

    try:
        with Image.open(input_path) as loaded:
            loaded.verify()
        with Image.open(input_path) as loaded:
            original = loaded.convert("RGBA")
            original.thumbnail((args.max_dimension, args.max_dimension), Image.Resampling.LANCZOS)
    except Exception as exc:
        return json_error("INVALID_IMAGE", f"Unable to decode input image: {exc}", 2)

    max_dimension = max(original.size)
    if args.max_dimension <= 0 or max_dimension <= 0:
        return json_error("INVALID_ARGUMENT", "--max-dimension must be positive", 2)

    normalized_path = output_dir / "original.png"
    original.save(normalized_path, format="PNG")
    layers_dir = output_dir / "layers"
    thumbnails_dir = output_dir / "thumbnails"
    layers_dir.mkdir(parents=True, exist_ok=True)
    thumbnails_dir.mkdir(parents=True, exist_ok=True)

    try:
        segmented = segment_background(original)
    except Exception as exc:
        return json_error("SEGMENTATION_FAILED", f"Segmentation failed: {exc}", 4)
    background_path = layers_dir / "background.png"
    segmented.save(background_path, format="PNG")

    objects = detect_objects(original, segmented, layers_dir, args.min_object_area)
    texts = [] if args.no_ocr else detect_text(original.convert("RGB"), layers_dir)

    manifest = [{
        "layer_id": "background",
        "label": "Background",
        "type": "background",
        "bounding_box": None,
        "file_path": str(background_path),
    }]
    manifest.extend(objects)
    manifest.extend(texts)

    text_manifest = [{
        "text": item["text_content"],
        "conf": int(item["confidence"]),
        "bbox": [
            item["bounding_box"]["x"],
            item["bounding_box"]["y"],
            item["bounding_box"]["x"] + item["bounding_box"]["width"],
            item["bounding_box"]["y"] + item["bounding_box"]["height"],
        ],
    } for item in texts]
    (output_dir / "text_manifest.json").write_text(json.dumps(text_manifest, indent=2), encoding="utf-8")

    # Copy the original Photoshop helper into the standalone package output.
    script_source = Path(__file__).resolve().parents[1] / "assets" / "import_text_layers.jsx"
    if script_source.is_file():
        (output_dir / "import_text_layers.jsx").write_text(script_source.read_text(encoding="utf-8"), encoding="utf-8")

    manifest_output = []
    files = [str(normalized_path), str(background_path)]
    for layer in manifest:
        source = Path(layer["file_path"])
        thumbnail_path = thumbnails_dir / f"{layer['layer_id']}.png"
        try:
            create_thumbnail(source, thumbnail_path)
        except Exception:
            Image.new("RGBA", (100, 100), (0, 0, 0, 0)).save(thumbnail_path, format="PNG")
        if source.is_file():
            files.append(str(source))
        files.append(str(thumbnail_path))
        manifest_output.append({
            **layer,
            "thumbnail_path": str(thumbnail_path),
            "bounding_box": layer["bounding_box"],
        })

    (output_dir / "layers.json").write_text(
        json.dumps(manifest_output, indent=2),
        encoding="utf-8",
    )

    if texts:
        overlay = original.convert("RGBA")
        draw = ImageDraw.Draw(overlay)
        for item in texts:
            box = item["bounding_box"]
            draw.rectangle(
                [box["x"], box["y"], box["x"] + box["width"], box["y"] + box["height"]],
                outline="red",
                width=2,
            )
        overlay.save(output_dir / "text_overlay.png", format="PNG")
        files.append(str(output_dir / "text_overlay.png"))

    psd_info = None
    if not args.no_psd:
        psd_path = output_dir / "result.psd"
        try:
            psd_info = generate_psd(manifest, original.size, psd_path)
            files.append(str(psd_path))
        except Exception as exc:
            return json_error("PSD_EXPORT_FAILED", f"PSD generation failed: {exc}", 5)

    files = sorted(set(files))
    result = {
        "success": True,
        "input": str(input_path),
        "output_directory": str(output_dir),
        "canvas_size": {"width": original.width, "height": original.height},
        "files": files,
        "counts": {
            "background": 1,
            "objects": len(objects),
            "text": len(texts),
            "layers": len(manifest),
        },
        "psd": psd_info,
        "message": "Processing completed successfully",
    }
    print(json.dumps(result, ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.check_dependencies:
        print(json.dumps({"success": True, "dependencies": check_dependencies()}, ensure_ascii=False))
        return 0
    if not args.input or not args.output:
        print(json.dumps({
            "success": False,
            "error": {"code": "MISSING_ARGUMENT", "message": "--input and --output are required"},
        }, ensure_ascii=False))
        return 2
    return process(args)


if __name__ == "__main__":
    sys.exit(main())
