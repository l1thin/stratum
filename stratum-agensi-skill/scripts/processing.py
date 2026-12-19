"""Standalone image segmentation and export pipeline from Stratum."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Iterable

import cv2
import numpy as np
from PIL import Image, ImageDraw


MIN_OBJECT_AREA = 1000


def segment_background(image: Image.Image) -> Image.Image:
    """Segment the foreground with rembg, then fall back to OpenCV GrabCut."""
    try:
        from rembg import remove

        with BytesIO() as buffer:
            image.convert("RGB").save(buffer, format="PNG")
            result_bytes = remove(buffer.getvalue())
        return Image.open(BytesIO(result_bytes)).convert("RGBA")
    except BaseException:
        return grabcut_segment(image)


def grabcut_segment(image: Image.Image) -> Image.Image:
    rgb = np.array(image.convert("RGB"))
    height, width = rgb.shape[:2]
    if width < 3 or height < 3:
        return image.convert("RGBA")

    mask = np.zeros((height, width), np.uint8)
    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    rect = (1, 1, width - 2, height - 2)
    cv2.grabCut(rgb, mask, rect, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)
    mask = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    result = image.convert("RGBA")
    result.putalpha(Image.fromarray(mask, mode="L"))
    return result


def detect_objects(original: Image.Image, segmented: Image.Image, output_dir: Path, min_object_area: int = MIN_OBJECT_AREA) -> list[dict]:
    """Extract external foreground contours as position-preserving transparent PNG layers."""
    mask = np.array(segmented.getchannel("A"))
    _, thresh = cv2.threshold(mask, 1, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    detections: list[dict] = []
    for index, contour in enumerate(contours, start=1):
        area = cv2.contourArea(contour)
        if area < min_object_area:
            continue
        x, y, w, h = cv2.boundingRect(contour)
        if w <= 0 or h <= 0:
            continue

        object_mask = np.zeros((original.height, original.width), dtype=np.uint8)
        cv2.drawContours(object_mask, [contour], -1, 255, thickness=-1)
        cropped_mask = Image.fromarray(object_mask[y:y + h, x:x + w], mode="L")
        cropped = original.crop((x, y, x + w, y + h)).convert("RGBA")
        cropped.putalpha(cropped_mask)

        file_path = output_dir / f"object_{index}.png"
        cropped.save(file_path, format="PNG")
        detections.append({
            "layer_id": f"object_{index}",
            "label": f"Object {index}",
            "type": "object",
            "bounding_box": {"x": int(x), "y": int(y), "width": int(w), "height": int(h)},
            "file_path": str(file_path),
        })
    return detections


def detect_text(image: Image.Image, output_dir: Path) -> list[dict]:
    """Detect text with PyTesseract, falling back to EasyOCR when available."""
    try:
        from pytesseract import Output, image_to_data

        data = image_to_data(image.convert("RGB"), output_type=Output.DICT, config="--psm 6")
        blocks: dict[tuple[int, int, int], dict] = {}
        for i, raw_text in enumerate(data["text"]):
            text = raw_text.strip()
            if not text:
                continue
            try:
                confidence = float(data["conf"][i])
            except (ValueError, TypeError):
                continue
            if confidence <= 60:
                continue
            key = (int(data["block_num"][i]), int(data["par_num"][i]), int(data["line_num"][i]))
            left, top, width, height = (
                int(data["left"][i]),
                int(data["top"][i]),
                int(data["width"][i]),
                int(data["height"][i]),
            )
            block = blocks.setdefault(key, {
                "text": [], "confs": [], "x1": left, "y1": top, "x2": left + width, "y2": top + height,
            })
            block["text"].append(text)
            block["confs"].append(confidence)
            block["x1"] = min(block["x1"], left)
            block["y1"] = min(block["y1"], top)
            block["x2"] = max(block["x2"], left + width)
            block["y2"] = max(block["y2"], top + height)

        detections = save_text_detections(image, blocks.values(), output_dir)
        if detections:
            return detections
    except Exception:
        pass

    try:
        import easyocr

        reader = easyocr.Reader(["en"], gpu=False)
        results = reader.readtext(np.array(image.convert("RGB")), detail=1)
        blocks = []
        for bbox, text, confidence in results:
            if not text.strip() or confidence * 100 <= 60:
                continue
            xs = [int(point[0]) for point in bbox]
            ys = [int(point[1]) for point in bbox]
            x, y = min(xs), min(ys)
            right, bottom = max(xs), max(ys)
            blocks.append({
                "text": [text.strip()],
                "confs": [float(confidence * 100)],
                "x1": x, "y1": y, "x2": right, "y2": bottom,
            })
        return save_text_detections(image, blocks, output_dir)
    except Exception:
        return []


def save_text_detections(image: Image.Image, blocks: Iterable[dict], output_dir: Path) -> list[dict]:
    detections = []
    for index, block in enumerate(blocks, start=1):
        text = " ".join(block["text"]).strip()
        confidence = sum(block["confs"]) / len(block["confs"])
        x, y = block["x1"], block["y1"]
        width, height = block["x2"] - x, block["y2"] - y
        if not text or width <= 0 or height <= 0:
            continue
        file_path = output_dir / f"text_{index}.png"
        detections.append({
            "layer_id": f"text_{index}",
            "label": f"Text {index}",
            "type": "text",
            "text_content": text,
            "confidence": float(confidence),
            "bounding_box": {"x": x, "y": y, "width": width, "height": height},
            "file_path": str(file_path),
        })
        text_box = image.crop((x, y, x + width, y + height)).convert("RGBA")
        text_box.save(file_path, format="PNG")
    return detections


def create_thumbnail(source: Path, destination: Path, size: tuple[int, int] = (100, 100)) -> None:
    with Image.open(source) as image:
        thumbnail = image.convert("RGBA")
        thumbnail.thumbnail(size, Image.Resampling.LANCZOS)
        thumbnail.save(destination, format="PNG")


def generate_psd(manifest: list[dict], canvas_size: tuple[int, int], output_path: Path) -> dict:
    from psd_tools import PSDImage

    psd = PSDImage.new("RGBA", canvas_size)
    created = 0
    for layer in manifest:
        source = Path(layer["file_path"])
        if not source.is_file():
            continue
        try:
            with Image.open(source) as image:
                pil_image = image.convert("RGBA")
                bbox = layer.get("bounding_box")
                if bbox:
                    x = int(bbox["x"])
                    y = int(bbox["y"])
                    pil_image = pil_image.crop((0, 0, int(bbox["width"]), int(bbox["height"])))
                    psd.create_pixel_layer(pil_image, name=layer["label"], top=y, left=x)
                else:
                    psd.create_pixel_layer(pil_image, name=layer["label"], top=0, left=0)
                created += 1
        except Exception:
            continue

    if created == 0:
        raise RuntimeError("PSD generation produced no valid layers")
    psd.save(str(output_path))
    reopened = PSDImage.open(str(output_path))
    layer_count = sum(1 for _ in reopened)
    return {"layer_count": layer_count, "file_size": output_path.stat().st_size}
