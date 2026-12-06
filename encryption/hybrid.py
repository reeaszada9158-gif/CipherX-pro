
import os
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.asymmetric.rsa import (
    RSAPublicKey,
    RSAPrivateKey
)


# CipherX Hybrid File Format
MAGIC = b"CXH1"

AES_KEY_SIZE = 32
NONCE_SIZE = 12
TAG_SIZE = 16

LENGTH_SIZE = 2
FIXED_HEADER_SIZE = len(MAGIC) + LENGTH_SIZE + NONCE_SIZE


def validate_public_key(public_key):
    """Validate the recipient's RSA public key."""

    if not isinstance(public_key, RSAPublicKey):
        raise TypeError("A valid RSA public key is required.")

    if public_key.key_size < 2048:
        raise ValueError("RSA key must be at least 2048 bits.")


def validate_private_key(private_key):
    """Validate the recipient's RSA private key."""

    if not isinstance(private_key, RSAPrivateKey):
        raise TypeError("A valid RSA private key is required.")

    if private_key.key_size < 2048:
        raise ValueError("RSA key must be at least 2048 bits.")


def create_oaep_padding():
    """Create secure RSA-OAEP parameters."""

    return padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None
    )


def encrypt_bytes(plain_data, public_key):
    """Encrypt data using AES-GCM and protect its key using RSA."""

    if not isinstance(plain_data, bytes):
        raise TypeError("File data must be bytes.")

    validate_public_key(public_key)

    # Generate a temporary random AES key
    aes_key = os.urandom(AES_KEY_SIZE)

    # Generate a fresh random nonce
    nonce = os.urandom(NONCE_SIZE)

    # Encrypt the AES key with recipient's RSA public key
    wrapped_key = public_key.encrypt(
        aes_key,
        create_oaep_padding()
    )

    if len(wrapped_key) > 65535:
        raise ValueError("RSA encrypted key is too large.")

    # Prepare file header
    header = (
        MAGIC
        + len(wrapped_key).to_bytes(LENGTH_SIZE, "big")
        + nonce
        + wrapped_key
    )

    # Encrypt original file data
    aes = AESGCM(aes_key)

    ciphertext = aes.encrypt(
        nonce,
        plain_data,
        header
    )

    # AES key is kept only in memory during processing
    del aes_key

    return header + ciphertext


def decrypt_bytes(encrypted_data, private_key):
    """Recover the AES key and decrypt authenticated file data."""

    if not isinstance(encrypted_data, bytes):
        raise TypeError("Encrypted data must be bytes.")

    validate_private_key(private_key)

    if len(encrypted_data) < FIXED_HEADER_SIZE + TAG_SIZE:
        raise ValueError("Incomplete hybrid encrypted file.")

    if not encrypted_data.startswith(MAGIC):
        raise ValueError("Invalid CipherX hybrid file.")

    # Read the wrapped AES key length
    length_start = len(MAGIC)
    length_end = length_start + LENGTH_SIZE

    wrapped_length = int.from_bytes(
        encrypted_data[length_start:length_end],
        "big"
    )

    if wrapped_length <= 0:
        raise ValueError("Invalid encrypted key length.")

    # Read nonce and wrapped AES key
    nonce_start = length_end
    nonce_end = nonce_start + NONCE_SIZE

    wrapped_start = nonce_end
    wrapped_end = wrapped_start + wrapped_length

    if wrapped_end + TAG_SIZE > len(encrypted_data):
        raise ValueError("Damaged hybrid encrypted file.")

    nonce = encrypted_data[nonce_start:nonce_end]

    wrapped_key = encrypted_data[wrapped_start:wrapped_end]

    header = encrypted_data[:wrapped_end]

    ciphertext = encrypted_data[wrapped_end:]

    # Recover temporary AES key using RSA private key
    try:

        aes_key = private_key.decrypt(
            wrapped_key,
            create_oaep_padding()
        )

    except ValueError as error:

        raise ValueError(
            "Wrong RSA private key or damaged encrypted key."
        ) from error

    if len(aes_key) != AES_KEY_SIZE:
        raise ValueError("Invalid recovered AES key.")

    # Verify and decrypt original data
    try:

        aes = AESGCM(aes_key)

        return aes.decrypt(
            nonce,
            ciphertext,
            header
        )

    except InvalidTag as error:

        raise ValueError(
            "File authentication failed. Data may be modified."
        ) from error

    finally:
        del aes_key


def write_new_file(output_path, data):
    """Save output without overwriting an existing file."""

    destination = Path(output_path)

    destination.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    created = False

    try:

        with destination.open("xb") as file:
            created = True
            file.write(data)

    except Exception:

        if created:
            destination.unlink(missing_ok=True)

        raise

    return destination


def encrypt_file(input_path, output_path, public_key):
    """Encrypt a file for the owner of an RSA public key."""

    source = Path(input_path)
    destination = Path(output_path)

    if not source.is_file():
        raise FileNotFoundError("Original file does not exist.")

    if source.resolve() == destination.resolve():
        raise ValueError("Input and output files must be different.")

    if destination.suffix.lower() != ".cxh":
        raise ValueError("Hybrid encrypted files must use .cxh extension.")

    original_data = source.read_bytes()

    encrypted_data = encrypt_bytes(
        original_data,
        public_key
    )

    return write_new_file(
        destination,
        encrypted_data
    )


def decrypt_file(input_path, output_path, private_key):
    """Decrypt a hybrid file using the matching RSA private key."""

    source = Path(input_path)
    destination = Path(output_path)

    if not source.is_file():
        raise FileNotFoundError("Encrypted file does not exist.")

    if source.resolve() == destination.resolve():
        raise ValueError("Input and output files must be different.")

    if source.suffix.lower() != ".cxh":
        raise ValueError("Select a .cxh hybrid encrypted file.")

    encrypted_data = source.read_bytes()

    original_data = decrypt_bytes(
        encrypted_data,
        private_key
    )

    return write_new_file(
        destination,
        original_data
    )


def is_hybrid_file(data):
    """Identify CipherX hybrid encrypted files."""

    return (
        isinstance(data, bytes)
        and data.startswith(MAGIC)
    )

