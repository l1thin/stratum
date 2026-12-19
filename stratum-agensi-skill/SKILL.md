---
name: stratum-image-layer-extractor
description: Use when a user wants to decompose a flat graphic, poster, design, or image into separate transparent foreground objects and text layers, remove its background, or export an editable layered PSD. Processes local JPG, PNG, and WebP files using Stratum's computer vision and OCR pipeline.

---

# Stratum Image Layer Extractor

## Overview

Use this skill to process a local image with Stratum's segmentation, contour object extraction, OCR, and PSD export pipeline. Processing is local: the skill does not upload images to a hosted service.

## When to use

- Segment a foreground from a flat or photographic image.
- Extract individual object regions as transparent PNG files.
- Generate a PSD with background and detected object raster layers.
- Locate text and produce a text manifest plus an optional Photoshop ExtendScript import helper.

## Required inputs

- `--input`: local JPG, PNG, or WebP path.
- `--output`: existing or new destination directory.
- Optional `--no-ocr`, `--no-psd`, `--overwrite`, and `--max-dimension`.

## Install

From the extracted skill directory:

```powershell
python scripts/setup.py
```

Windows venv:

```powershell
.venv\Scripts\python.exe scripts\check_dependencies.py
.venv\Scripts\python.exe scripts\main.py --input "C:\path\image.png" --output "C:\path\results"
```

Linux/macOS:

```bash
python3 scripts/setup.py
.venv/bin/python scripts/check_dependencies.py
.venv/bin/python scripts/main.py --input "/path/image.png" --output "/path/results"
```

## Dependency verification

```text
python scripts/check_dependencies.py
python scripts/main.py --check-dependencies
```

Required packages are Pillow, OpenCV, NumPy, and psd-tools. rembg enables AI segmentation. PyTesseract requires a separate Tesseract executable. EasyOCR is an optional OCR fallback. See `references/technical_requirements.md` for hardware and model details.

## Execution workflow

1. Resolve package-relative paths from the installed skill directory.
2. Validate the input and output.
3. Resize to `--max-dimension` when needed.
4. Run rembg segmentation; fall back to OpenCV GrabCut when rembg or its model is unavailable.
5. Detect external foreground contours and save cropped transparent PNG objects.
6. Unless `--no-ocr` is set, detect text and save `text_manifest.json`.
7. Generate `result.psd` unless `--no-psd` is set.
8. Parse the JSON response and report the generated paths.

Command:

```text
python scripts/main.py --input "<input>" --output "<output>" [--no-ocr] [--no-psd] [--overwrite] [--max-dimension 2048]
```

## Outputs

- `original.png`: normalized transparent-capable source.
- `layers/background.png`: segmented foreground RGBA image.
- `layers/object_<n>.png`: contour-isolated transparent object PNG.
- `layers/text_<n>.png`: OCR text block placeholders.
- `thumbnails/*.png`: preview thumbnails.
- `layers.json`: machine-readable layer manifest.
- `text_manifest.json`: OCR text and bounding boxes.
- `text_overlay.png`: OCR bounding-box overlay when text is detected.
- `import_text_layers.jsx`: Photoshop helper for editable text layers.
- `result.psd`: raster PSD export.

## Result format

Success is emitted only after processing. The JSON includes `success`, `input`, `output_directory`, `canvas_size`, `files`, `counts`, `psd`, and `message`.

Exit codes: `0` success, `2` invalid input or arguments, `3` unsafe or non-empty output, `4` segmentation failure, `5` PSD export failure.

On failure, return the JSON `error.code` and `error.message` verbatim and do not claim that output files were generated.

## Agent execution instructions

When a user requests image decomposition:

1. Identify the local image path.
2. Choose an output directory.
3. Run the CLI using the required arguments.
4. Capture and parse the JSON output.
5. Verify that success is true.
6. Report the generated PSD, PNG layers, and manifests.
7. Never claim successful processing if the CLI returns an error.

Example:

python scripts/main.py \
  --input "/path/to/design.png" \
  --output "/path/to/output"

## Limitations

- This is contour and rembg-based extraction, not SAM interactive segmentation.
- PSD text remains raster by default; the JSX helper recreates text manually in Photoshop.
- OCR accuracy depends on Tesseract/EasyOCR models and image quality.
- JPEG/WebP inputs are normalized to RGBA PNG internally.
- `--overwrite` only permits replacement inside the selected output directory; input files are never modified.

## Licensing

Stratum is proprietary software. Its source code and supporting
materials remain subject to their applicable copyright and licence
terms.

Agensi purchases grant buyers the personal, non-transferable
right to use the skill through their connected agent, subject
to Agensi's platform terms.
