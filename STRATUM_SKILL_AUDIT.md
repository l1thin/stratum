# Stratum to AI Skill Conversion Audit

## Repository analysis

The repository contains a React/Vite frontend and a FastAPI backend. The processing implementation is in `image-to-psd-backend/`, with background segmentation, contour object detection, OCR, manifest assembly, and PSD generation split into service modules. The original web API is not required for the standalone package.

## Verified original functionality

- Upload preprocessing: converts supported images to RGB, resizes to 2048 pixels, and stores PNG.
- rembg background removal using U-2-Net.
- OpenCV GrabCut fallback.
- External contour detection and bounding-box object extraction.
- Tesseract OCR with EasyOCR fallback.
- Manifest and thumbnail generation.
- psd-tools raster PSD export.
- Text manifest and Photoshop ExtendScript helper.

## Reused components

The standalone implementation reuses and adapts the actual algorithms and output concepts from:

- `services/segmentor.py`: rembg plus GrabCut fallback.
- `services/object_detector.py`: OpenCV contour detection and transparent crop extraction.
- `services/ocr_service.py`: PyTesseract and EasyOCR text detection.
- `services/manifest_builder.py`: layer manifest, thumbnails, text overlay, and text manifest.
- `services/psd_generator.py`: psd-tools raster export.
- `utils/import_text_layers.jsx`: Photoshop editable-text import helper.

## Excluded components

- React frontend and Vite dependencies.
- FastAPI server and CORS configuration.
- Web job queue and status API.
- Authentication, database, payment, and deployment configuration.
- Docker, Hugging Face, and private environment files.
- Existing virtual environments and node_modules.
- Existing test artifacts and output directories.

## Standalone implementation decisions

- A synchronous CLI replaces background threads and web job storage.
- Every generated file is constrained to the selected output directory.
- Input output overlap is rejected.
- PNG, JPG, and JPEG are accepted; WebP is supported and normalized to PNG.
- The original 20 MB and 2048-pixel limits are retained.
- Object crops use the original image and contour mask at their original pixel coordinates.
- PSD object layers are positioned at detected bounding-box coordinates.
- rembg failure falls back to GrabCut rather than falsely reporting success.
- OCR is optional and can be skipped.
- PSD export is optional and can be skipped.
- Missing rembg, OCR engines, or model resources are documented and handled without secret downloads.

## Intellectual property

The repository license is proprietary: "All rights reserved." The original code may not be copied, sold, or redistributed without explicit permission from the copyright holder. This package should not be commercially distributed until the owner confirms written authorization and a suitable commercial license strategy.

## Third-party and model concerns

- U2-Net/rembg model must be obtained and used under its applicable model licence.
- EasyOCR and PyTorch add substantial weight and license obligations.
- Tesseract licensing and system executable distribution must be verified.
- Adobe Photoshop and source assets are not redistributed.
- OpenCV, NumPy, Pillow, psd-tools, rembg, Tesseract, EasyOCR, and PyTorch notices are summarized in `THIRD_PARTY_NOTICES.md`.

## External hosting

No hosted backend is used. Optional model and dependency acquisition is internet-dependent and must be disclosed. No images are transmitted.
