
import os
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt


# CipherX encrypted file format
MAGIC = b"CXF1"

# Cryptographic settings
SALT_SIZE = 16
NONCE_SIZE = 12
KEY_SIZE = 32

SCRYPT_N = 2**14
SCRYPT_R = 8
SCRYPT_P = 1

HEADER_SIZE = len(MAGIC) + SALT_SIZE + NONCE_SIZE


def validate_password(password):
    """Validate the password supplied by the user."""

    if not isinstance(password, str):
        raise TypeError("Password must be a string.")

    if not password:
        raise ValueError("Password cannot be empty.")

    return password.encode("utf-8")


def derive_key(password, salt):
    """Derive a 256-bit encryption key using Scrypt."""

    password_bytes = validate_password(password)

    if not isinstance(salt, bytes) or len(salt) != SALT_SIZE:
        raise ValueError("Invalid encryption salt.")

    kdf = Scrypt(
        salt=salt,
        length=KEY_SIZE,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P
    )

    return kdf.derive(password_bytes)


def encrypt_bytes(plain_data, password):
    """Encrypt binary data using AES-256-GCM."""

    if not isinstance(plain_data, bytes):
        raise TypeError("File data must be bytes.")

    validate_password(password)

    # Generate fresh random values for every encryption
    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)

    # Generate encryption key
    key = derive_key(password, salt)

    # Create authenticated header
    header = MAGIC + salt + nonce

    # Encrypt and authenticate the data
    aes = AESGCM(key)

    encrypted_data = aes.encrypt(
        nonce,
        plain_data,
        header
    )

    return header + encrypted_data


def decrypt_bytes(encrypted_data, password):
    """Decrypt and authenticate a CipherX encrypted payload."""

    if not isinstance(encrypted_data, bytes):
        raise TypeError("Encrypted data must be bytes.")

    validate_password(password)

    if len(encrypted_data) < HEADER_SIZE + 16:
        raise ValueError("Invalid or incomplete CipherX file.")

    # Check CipherX file identifier
    if not encrypted_data.startswith(MAGIC):
        raise ValueError("This is not a valid CipherX file.")

    # Extract header information
    header = encrypted_data[:HEADER_SIZE]

    salt_start = len(MAGIC)
    salt_end = salt_start + SALT_SIZE

    salt = encrypted_data[salt_start:salt_end]

    nonce = encrypted_data[salt_end:HEADER_SIZE]

    ciphertext = encrypted_data[HEADER_SIZE:]

    # Recreate the original encryption key
    key = derive_key(password, salt)

    aes = AESGCM(key)

    try:
        # Authentication is checked before plaintext is returned
        return aes.decrypt(
            nonce,
            ciphertext,
            header
        )

    except InvalidTag as error:
        raise ValueError(
            "Wrong password or encrypted file has been modified."
        ) from error


def is_cipherx_file(file_data):
    """Identify files using the CipherX file header."""

    return (
        isinstance(file_data, bytes)
        and file_data.startswith(MAGIC)
    )


def write_new_file(output_path, file_data):
    """Create an output file without overwriting existing files."""

    destination = Path(output_path)

    destination.parent.mkdir(parents=True, exist_ok=True)

    created = False

    try:
        with destination.open("xb") as file:
            created = True
            file.write(file_data)

    except Exception:
        if created:
            destination.unlink(missing_ok=True)
        raise

    return destination


def encrypt_file(input_path, output_path, password):
    """Encrypt a file and save it with the selected output path."""

    source = Path(input_path)
    destination = Path(output_path)

    if not source.is_file():
        raise FileNotFoundError(f"Input file not found: {source}")

    if source.resolve() == destination.resolve():
        raise ValueError("Input and output files must be different.")

    if destination.suffix.lower() != ".cxf":
        raise ValueError("Encrypted output must use the .cxf extension.")

    # Read the original file without modifying it
    original_data = source.read_bytes()

    encrypted_data = encrypt_bytes(
        original_data,
        password
    )

    return write_new_file(destination, encrypted_data)


def decrypt_file(input_path, output_path, password):
    """Decrypt a CipherX file and save the restored original."""

    source = Path(input_path)
    destination = Path(output_path)

    if not source.is_file():
        raise FileNotFoundError(f"Encrypted file not found: {source}")

    if source.resolve() == destination.resolve():
        raise ValueError("Input and output files must be different.")

    if source.suffix.lower() != ".cxf":
        raise ValueError("Please select a .cxf encrypted file.")

    encrypted_data = source.read_bytes()

    # Authentication must succeed before creating the output
    original_data = decrypt_bytes(
        encrypted_data,
        password
    )

    return write_new_file(destination, original_data)
