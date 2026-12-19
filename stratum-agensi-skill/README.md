# Stratum Standalone AI Agent Skill

This package runs Stratum's local image segmentation and export pipeline without the original FastAPI, React, database, authentication, or hosted backend.

## Quick start

```text
python scripts/setup.py
python scripts/check_dependencies.py
python scripts/main.py --input "path/to/image.png" --output "path/to/results"
```

## Files

- `SKILL.md`: agent instructions.
- `scripts/main.py`: CLI and JSON result interface.
- `scripts/processing.py`: segmentation, object extraction, OCR, and PSD implementation.
- `scripts/check_dependencies.py`: dependency validation.
- `scripts/setup.py`: local virtual-environment setup.
- `references/`: requirements and troubleshooting.
- `examples/usage.md`: workflows.
- `assets/import_text_layers.jsx`: Photoshop text import helper.
