# Usage examples

## Basic extraction

```text
python scripts/main.py --input "/work/photo.png" --output "/work/photo layers"
```

## Skip OCR

```text
python scripts/main.py --input "/work/photo.jpg" --output "/work/photo layers" --no-ocr
```

## PNG and manifest only

```text
python scripts/main.py --input "/work/photo.webp" --output "/work/results" --no-psd
```

## Existing output

```text
python scripts/main.py --input "/work/photo.png" --output "/work/results" --overwrite
```

The agent should parse stdout as JSON and use the `files` array for generated resources.
