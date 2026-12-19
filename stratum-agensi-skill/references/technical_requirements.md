# Technical requirements

## Runtime

- Python 3.11 recommended; Python 3.10 or newer may work.
- Windows 10/11, Linux, or macOS.
- 64-bit runtime.

## Minimum dependencies

- Pillow
- OpenCV headless
- NumPy
- psd-tools
- rembg and onnxruntime for AI segmentation
- pytesseract plus a Tesseract executable for primary OCR
- easyocr and PyTorch for OCR fallback

Install from `requirements.txt` with a virtual environment. The package does not include model weights. rembg's U2-Net model may be downloaded to the buyer's local cache on first use; the package does not silently perform hidden downloads.

## Hardware

- CPU: usable with 4 GB RAM for small images.
- Recommended: 8 GB RAM and SSD storage.
- High-resolution or EasyOCR workloads: 16 GB RAM.
- GPU: optional. The current EasyOCR fallback uses CPU mode.
- Disk: 3 GB free recommended for rembg, OCR libraries, and model caches.

## Limits

- Input size: 20 MB.
- Default max dimension: 2048 pixels.
- Supported inputs: JPEG, PNG, and WebP.
- Output: PNG, PSD, JSON, and JSX.
