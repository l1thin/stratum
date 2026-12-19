# Skill Test Report

## Environment

- Platform: Windows
- Python: 3.11.0
- Pillow: 12.2.0
- OpenCV: 4.13.0
- NumPy: 2.4.6
- psd-tools: 1.17.1
- rembg: 2.0.75
- pytesseract: 0.3.13
- EasyOCR: 1.7.2
- Tesseract: not independently verified as a system executable

## Actual test results

| Test | Status | Evidence |
|---|---|---|
| Dependency checker | PASSED | Required and optional dependency status reported successfully |
| CLI help | PASSED | Help exits successfully |
| Valid generated JPG | PASSED | rembg segmentation, 2 objects, OCR text, PSD generated |
| Valid transparent PNG | PASSED | 320x240 PNG; 2 objects; PSD generated |
| JPG with output path containing spaces | PASSED | JSON success and all requested files generated |
| `--no-ocr --no-psd` | PASSED | PNG/JSON outputs generated without OCR or PSD |
| Missing input | PASSED | Exit 2, `INPUT_MISSING` JSON |
| Invalid PNG data | PASSED | Exit 2, `INVALID_IMAGE` JSON |
| Unsupported GIF | PASSED | Exit 2, `UNSUPPORTED_FORMAT` JSON |
| Automated pytest | PASSED | 2 tests passed |
| Fresh ZIP extraction | PASSED | Extracted CLI processed a generated PNG and PSD outside the repository |
| ZIP integrity/frontmatter/archive paths | PASSED | CRC check, root `SKILL.md`, YAML fields, and no unsafe paths |
| Clean environment installation | NOT TESTED | Dependency setup was not run in a disposable clean virtual environment |
| Fresh rembg model download | NOT TESTED | Existing local U2-Net cache was available |
| High-resolution image | NOT TESTED | No suitable authorized fixture was available |
| Multiple-object accuracy | PARTIAL | Synthetic fixtures produced multiple layers but no accuracy benchmark is claimed |
| Transparency preservation | PASSED | Transparent PNG fixture produced RGBA background/object outputs |
| PSD reopen/count | PASSED | PSD files reopened and layer counts returned |
| GPU execution | NOT TESTED | CPU-only environment |
| Tesseract system executable | NOT TESTED | Python wrapper was available, but no independent Tesseract version check was performed |

## ZIP

- Location: `stratum-agensi-skill.zip`
- Size: 13,018 bytes
- File count: 13
- SHA-256: `c01d62f5760cd6cc8eb8aeca4f894e1521cb55ee585fc059964f7baa5727514c`
