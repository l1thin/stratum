# Troubleshooting

## rembg is missing or segmentation is slow

The CLI falls back to OpenCV GrabCut. Install rembg and onnxruntime for the original AI segmentation stage.

## rembg model cannot be downloaded

The package makes no guarantee that network access is available. Install rembg and allow the official U2-Net model download during a supervised first run, or use GrabCut.

## OCR is missing

Install Tesseract and ensure `tesseract --version` works. If both Tesseract and EasyOCR fail, rerun with `--no-ocr`.

## PSD export fails

Verify psd-tools and Pillow installations, and confirm sufficient disk space and write permissions.

## Output directory is not empty

Pass `--overwrite`. The CLI restricts writes to that directory and never modifies the input file.
