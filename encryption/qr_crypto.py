"""CipherX QR encryption backend.

QR codes carry AES-256-GCM ciphertext only. Passwords are never embedded.
Large encrypted payloads are split into numbered QR parts and reassembled
before authenticated decryption.
"""
from __future__ import annotations

import base64
import json
import secrets
import struct
from pathlib import Path

from encryption.aes_gcm import encrypt_bytes, decrypt_bytes, write_new_file

QR_FORMAT = "CIPHERX-QR-1"
QR_CHUNK_BYTES = 900
FILE_MAGIC = b"CXQRF1"
TEXT_MAGIC = b"CXQRT1"


def _make_part_records(encrypted_data: bytes, chunk_size: int = QR_CHUNK_BYTES):
    if not isinstance(encrypted_data, bytes) or not encrypted_data:
        raise ValueError("Encrypted data cannot be empty.")
    if isinstance(chunk_size, bool) or not isinstance(chunk_size, int) or not 1 <= chunk_size <= 1200:
        raise ValueError("QR chunk size must be between 1 and 1200 bytes.")
    chunks = [encrypted_data[i:i + chunk_size] for i in range(0, len(encrypted_data), chunk_size)]
    session_id = secrets.token_hex(12)
    total = len(chunks)
    return [
        {
            "format": QR_FORMAT,
            "session": session_id,
            "part": index,
            "total": total,
            "data": base64.b64encode(chunk).decode("ascii"),
        }
        for index, chunk in enumerate(chunks, start=1)
    ]


def _records_to_encrypted_data(records):
    if not records:
        raise ValueError("No QR code data was supplied.")
    parsed = []
    for record in records:
        if isinstance(record, (str, bytes)):
            try:
                record = json.loads(record)
            except (TypeError, ValueError) as exc:
                raise ValueError("A QR code does not contain valid CipherX data.") from exc
        if not isinstance(record, dict) or record.get("format") != QR_FORMAT:
            raise ValueError("This QR code is not a CipherX QR code.")
        parsed.append(record)

    session_ids = {item.get("session") for item in parsed}
    totals = {item.get("total") for item in parsed}
    if len(session_ids) != 1 or None in session_ids or len(totals) != 1:
        raise ValueError("QR codes belong to different sessions or have inconsistent metadata.")
    total = next(iter(totals))
    if isinstance(total, bool) or not isinstance(total, int) or not 1 <= total <= 100000:
        raise ValueError("Invalid QR part count.")

    parts = {}
    for item in parsed:
        index = item.get("part")
        if isinstance(index, bool) or not isinstance(index, int) or not 1 <= index <= total:
            raise ValueError("Invalid QR part number.")
        if index in parts:
            raise ValueError(f"QR part {index} was supplied more than once.")
        try:
            chunk = base64.b64decode(item["data"], validate=True)
        except (KeyError, ValueError, TypeError) as exc:
            raise ValueError(f"QR part {index} contains invalid data.") from exc
        if not chunk:
            raise ValueError(f"QR part {index} is empty.")
        parts[index] = chunk

    missing = sorted(set(range(1, total + 1)) - set(parts))
    if missing:
        preview = ", ".join(map(str, missing[:10]))
        suffix = "..." if len(missing) > 10 else ""
        raise ValueError(f"Missing QR parts: {preview}{suffix}")
    return b"".join(parts[index] for index in range(1, total + 1))


def _save_qr_parts(encrypted_data: bytes, output_dir, chunk_size=QR_CHUNK_BYTES):
    try:
        import qrcode
        from qrcode.constants import ERROR_CORRECT_L
    except ImportError as exc:
        raise RuntimeError("QR generation dependency missing. Install qrcode[pil].") from exc

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    records = _make_part_records(encrypted_data, chunk_size)
    paths = []
    for record in records:
        payload = json.dumps(record, separators=(",", ":"))
        qr = qrcode.QRCode(version=None, error_correction=ERROR_CORRECT_L, box_size=8, border=4)
        qr.add_data(payload)
        qr.make(fit=True)
        image = qr.make_image(fill_color="black", back_color="white")
        path = destination / f"cipherx_qr_{record['part']:04d}_of_{record['total']:04d}.png"
        if path.exists():
            raise FileExistsError(f"QR output already exists: {path}")
        image.save(path)
        paths.append(path)
    return paths


def encrypt_text_to_qr(text: str, password: str, output_dir):
    if not isinstance(text, str) or not text:
        raise ValueError("Enter some text before generating a QR code.")
    encrypted = encrypt_bytes(TEXT_MAGIC + text.encode("utf-8"), password)
    return _save_qr_parts(encrypted, output_dir)


def decrypt_text_from_qr(image_paths, password: str) -> str:
    encrypted = _read_qr_images(image_paths)
    plaintext = decrypt_bytes(encrypted, password)
    if not plaintext.startswith(TEXT_MAGIC):
        raise ValueError("The encrypted QR payload is not a CipherX text message.")
    try:
        return plaintext[len(TEXT_MAGIC):].decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("Decrypted text is not valid UTF-8.") from exc


def encrypt_file_to_qr(input_path, password: str, output_dir):
    source = Path(input_path)
    if not source.is_file():
        raise FileNotFoundError(f"Input file not found: {source}")
    filename = source.name.encode("utf-8")
    if not filename or len(filename) > 65535:
        raise ValueError("The file name is too long for the QR package.")
    # The filename is inside the authenticated encrypted plaintext, not visible in QR metadata.
    envelope = FILE_MAGIC + struct.pack(">H", len(filename)) + filename + source.read_bytes()
    encrypted = encrypt_bytes(envelope, password)
    return _save_qr_parts(encrypted, output_dir)


def decrypt_file_from_qr(image_paths, password: str, output_path=None):
    encrypted = _read_qr_images(image_paths)
    plaintext = decrypt_bytes(encrypted, password)
    if not plaintext.startswith(FILE_MAGIC) or len(plaintext) < len(FILE_MAGIC) + 2:
        raise ValueError("The encrypted QR payload is not a CipherX file package.")
    offset = len(FILE_MAGIC)
    name_length = struct.unpack(">H", plaintext[offset:offset + 2])[0]
    name_start = offset + 2
    name_end = name_start + name_length
    if name_length == 0 or name_end > len(plaintext):
        raise ValueError("The encrypted QR file metadata is damaged.")
    try:
        original_name = plaintext[name_start:name_end].decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("The original file name is invalid.") from exc
    # Never allow embedded paths to escape the selected destination directory.
    safe_name = Path(original_name).name
    if safe_name != original_name or safe_name in {"", ".", ".."}:
        raise ValueError("The encrypted package contains an unsafe file name.")
    if output_path is None:
        raise ValueError("Choose an output path for the restored file.")
    destination = Path(output_path)
    if destination.exists() or destination.is_dir():
        raise FileExistsError(f"Output already exists: {destination}")
    return write_new_file(destination, plaintext[name_end:])


def _read_qr_images(image_paths):
    try:
        import cv2
    except ImportError as exc:
        raise RuntimeError("QR scanning dependency missing. Install opencv-python.") from exc
    paths = [Path(path) for path in image_paths]
    if not paths:
        raise ValueError("Select at least one QR image.")
    detector = cv2.QRCodeDetector()
    records = []
    for path in paths:
        if not path.is_file():
            raise FileNotFoundError(f"QR image not found: {path}")
        image = cv2.imread(str(path))
        if image is None:
            raise ValueError(f"Could not open QR image: {path.name}")
        decoded, points, _ = detector.detectAndDecode(image)
        if not decoded:
            raise ValueError(f"No readable QR code found in: {path.name}")
        records.append(decoded)
    return _records_to_encrypted_data(records)
