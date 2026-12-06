"""File metadata and integrity reporting for CipherX."""

import mimetypes
from datetime import datetime
from pathlib import Path

from security.integrity_checker import calculate_sha256


def format_file_size(size_bytes):
    """Return a human-readable file size."""
    size = float(size_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB":
            if unit == "B":
                return f"{int(size)} {unit}"
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{size_bytes} B"


def analyze_file(file_path):
    """Return basic metadata and a SHA-256 hash for an existing file."""
    source = Path(file_path)

    if not source.exists():
        raise FileNotFoundError("Selected file does not exist.")
    if not source.is_file():
        raise ValueError("Please select a file, not a folder.")

    stat = source.stat()
    mime_type, _encoding = mimetypes.guess_type(source.name)

    # On Windows, st_ctime represents creation time.
    created = datetime.fromtimestamp(stat.st_ctime).strftime("%Y-%m-%d %H:%M:%S")
    modified = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")

    return {
        "file_name": source.name,
        "full_path": str(source.resolve()),
        "extension": source.suffix.lower() or "No extension",
        "size_bytes": stat.st_size,
        "size_readable": format_file_size(stat.st_size),
        "file_type": mime_type or "Unknown / not identified",
        "created_at": created,
        "modified_at": modified,
        "sha256": calculate_sha256(source),
        "algorithm": "SHA-256",
    }
