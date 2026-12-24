"""Extract the bundled ExifTool from one of our own published portable zips.

SourceForge only keeps recent ExifTool archives, so CI reuses the copy shipped in an
earlier release. That release was built from the archive verified by SHA256, and the
zip itself is pinned here by --sha256.

Usage:
    python scripts/ci/extract_exiftool.py --zip portable.zip --sha256 <hex> --output-dir exiftool

Writes exiftool.exe and exiftool_files/ (the EXIFTOOL_DIR layout expected by the spec).
"""

from __future__ import annotations

import argparse
import hashlib
import sys
import tempfile
import zipfile
from pathlib import Path

from PyInstaller.archive.readers import CArchiveReader

EXE_NAME = "AzureKilnPhotoTool.exe"


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract ExifTool from a portable zip")
    parser.add_argument("--zip", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    actual = hashlib.sha256(args.zip.read_bytes()).hexdigest()
    if actual != args.sha256.lower():
        print(f"error: SHA256 mismatch: expected {args.sha256}, got {actual}", file=sys.stderr)
        return 1

    count = 0
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(args.zip) as zf:
            exe = zf.extract(EXE_NAME, tmp)
        reader = CArchiveReader(exe)
        for name in reader.toc:
            relative = name.replace("\\", "/")
            if relative != "exiftool.exe" and not relative.startswith("exiftool_files/"):
                continue
            target = args.output_dir / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(reader.extract(name))
            count += 1

    if not count:
        print("error: no ExifTool files found in the bundled exe", file=sys.stderr)
        return 1
    print(f"extracted {count} ExifTool files to {args.output_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
