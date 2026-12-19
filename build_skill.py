#!/usr/bin/env python3
"""Build, validate, and test the Stratum Agensi skill ZIP."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "stratum-agensi-skill"
ZIP_PATH = ROOT / "stratum-agensi-skill.zip"

ALLOWLIST = [
    "SKILL.md",
    "README.md",
    "requirements.txt",
    "THIRD_PARTY_NOTICES.md",
    "scripts/main.py",
    "scripts/processing.py",
    "scripts/check_dependencies.py",
    "scripts/setup.py",
    "assets/import_text_layers.jsx",
    "references/installation.md",
    "references/troubleshooting.md",
    "references/technical_requirements.md",
    "examples/usage.md",
]


def frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise RuntimeError("SKILL.md does not start with YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end < 0:
        raise RuntimeError("SKILL.md has unterminated YAML frontmatter")
    fields = {}
    for line in text[4:end].splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip()
    if not fields.get("name") or not fields.get("description"):
        raise RuntimeError("SKILL.md frontmatter requires name and description")
    return fields


def validate_source():
    fields = frontmatter(SOURCE / "SKILL.md")
    for relative in ALLOWLIST:
        path = SOURCE / relative
        if not path.is_file():
            raise RuntimeError(f"Missing package file: {relative}")
    return fields


def build_archive():
    if ZIP_PATH.exists():
        ZIP_PATH.unlink()
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for relative in ALLOWLIST:
            path = SOURCE / relative
            archive.write(path, relative)


def validate_archive():
    with zipfile.ZipFile(ZIP_PATH, "r") as archive:
        bad = archive.testzip()
        if bad:
            raise RuntimeError(f"Corrupt ZIP entry: {bad}")
        names = archive.namelist()
        if "SKILL.md" not in names:
            raise RuntimeError("SKILL.md is not at ZIP root")
        for name in names:
            if name.startswith("/") or ".." in Path(name).parts:
                raise RuntimeError(f"Unsafe archive path: {name}")
        with tempfile.TemporaryDirectory(prefix="stratum-skill-") as temp:
            extracted = Path(temp) / "extracted"
            archive.extractall(extracted)
            extracted_skill = extracted / "SKILL.md"
            frontmatter(extracted_skill)
            for relative in ALLOWLIST:
                if not (extracted / relative).is_file():
                    raise RuntimeError(f"Extracted file missing: {relative}")
            check = subprocess.run(
                [sys.executable, str(extracted / "scripts" / "main.py"), "--help"],
                capture_output=True,
                text=True,
                check=False,
            )
            if check.returncode != 0:
                raise RuntimeError("Extracted CLI --help failed")
    return len(zipfile.ZipFile(ZIP_PATH).namelist())


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    fields = validate_source()
    build_archive()
    file_count = validate_archive()
    digest = sha256(ZIP_PATH)
    print(json.dumps({
        "success": True,
        "zip": str(ZIP_PATH),
        "size_bytes": ZIP_PATH.stat().st_size,
        "file_count": file_count,
        "sha256": digest,
        "skill_name": fields["name"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
