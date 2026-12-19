# AGENSI_LISTING

## Recommended skill name

Stratum: Local Image to PSD Layers

## Short summary

Local image segmentation skill that extracts transparent foreground and object PNG layers, creates OCR text manifests, and exports a raster PSD.

## Detailed description

Process a local JPG, PNG, or WebP image entirely on the buyer's machine. Stratum isolates the foreground with rembg or a local GrabCut fallback, extracts object contours as separate transparent PNG files, detects text with Tesseract or EasyOCR, and writes a PSD plus a machine-readable layer manifest. No hosted backend or image upload is required.

## Key features

- Local rembg/U2-Net foreground segmentation with OpenCV GrabCut fallback
- Transparent object and background PNG extraction
- Raster PSD export with positioned object and text layers
- Tesseract OCR with optional EasyOCR fallback
- JSON manifests, OCR overlays, thumbnails, and Photoshop text import helper
- Strict input validation and package-relative local execution

## Target audience

Designers, marketers, asset preparation workflows, Photoshop users, and AI agents operating on local image files.

## Supported formats

Input: JPG/JPEG, PNG, and WebP, up to 20 MB. Output: PNG, PSD, JSON, and JSX.

## Technical requirements

- Python 3.11 recommended
- Windows, Linux, or macOS
- Pillow, OpenCV headless, NumPy, psd-tools
- Optional rembg/onnxruntime, Tesseract, and EasyOCR
- 8 GB RAM recommended; 16 GB recommended for EasyOCR/high-resolution images
- Internet access may be required during first rembg or EasyOCR model setup

## Example prompts

- Segment this PNG and extract every object as a transparent PNG.
- Convert this image to a PSD with separate object layers.
- Find text in this JPG and create a text manifest.
- Extract the foreground with rembg and save the results locally.

## Known limitations

- Contour-based object extraction is not interactive SAM segmentation.
- OCR accuracy varies by image quality.
- Text is represented by raster layers in PSD; the JSX helper recreates editable text manually in Photoshop.
- Adobe Photoshop is required only for the optional editable-text workflow.
- High-resolution processing can require substantial CPU and RAM.

## Privacy

The skill processes local files and does not transmit images to a hosted backend. First-time rembg/EasyOCR model acquisition may access official model sources, and Tesseract/EasyOCR data stays local.

## Categories and tags

Categories: Image Processing, Graphic Design, Computer Vision

Tags: image segmentation, background removal, transparent png, object extraction, PSD, OCR, Photoshop, local processing

## Suggested selling price

$9.99. This is a self-contained, locally executable image-decomposition workflow with PSD export and OCR. The price should remain provisional until buyers validate compatibility and a commercial licence is confirmed.
