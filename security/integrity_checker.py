
import hashlib
import hmac
from pathlib import Path


CHUNK_SIZE = 1024 * 1024


def calculate_sha256(file_path):
    """Calculate SHA-256 hash without loading the whole file."""

    source = Path(file_path)

    if not source.is_file():
        raise FileNotFoundError("File does not exist.")

    sha256 = hashlib.sha256()

    with source.open("rb") as file:

        while True:

            chunk = file.read(CHUNK_SIZE)

            if not chunk:
                break

            sha256.update(chunk)

    return sha256.hexdigest()


def verify_sha256(file_path, expected_hash):
    """Compare a file's actual hash with a trusted expected hash."""

    if not isinstance(expected_hash, str):
        raise TypeError("Expected hash must be a string.")

    expected_hash = expected_hash.strip().lower()

    if len(expected_hash) != 64:
        raise ValueError("SHA-256 hash must contain 64 hexadecimal characters.")

    try:
        int(expected_hash, 16)
    except ValueError as error:
        raise ValueError("Invalid SHA-256 hash format.") from error

    actual_hash = calculate_sha256(file_path)

    return hmac.compare_digest(actual_hash, expected_hash)


def get_file_integrity_report(file_path):
    """Generate a basic file integrity report."""

    source = Path(file_path)

    file_hash = calculate_sha256(source)

    return {
        "file_name": source.name,
        "file_size": source.stat().st_size,
        "algorithm": "SHA-256",
        "sha256": file_hash
    }
