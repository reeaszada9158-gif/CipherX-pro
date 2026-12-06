
import base64
import json
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.asymmetric.rsa import (
    RSAPrivateKey,
    RSAPublicKey
)


MAGIC = b"CXSIG1"


def validate_private_key(private_key):
    if not isinstance(private_key, RSAPrivateKey):
        raise TypeError("A valid RSA private key is required.")

    if private_key.key_size < 2048:
        raise ValueError("RSA key must be at least 2048 bits.")


def validate_public_key(public_key):
    if not isinstance(public_key, RSAPublicKey):
        raise TypeError("A valid RSA public key is required.")

    if public_key.key_size < 2048:
        raise ValueError("RSA key must be at least 2048 bits.")


def create_signature(data, private_key):
    """Create an RSA-PSS digital signature."""

    if not isinstance(data, bytes):
        raise TypeError("Data must be bytes.")

    validate_private_key(private_key)

    signature = private_key.sign(
        data,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )

    return signature


def verify_signature(data, signature, public_key):
    """Verify a digital signature."""

    if not isinstance(data, bytes):
        raise TypeError("Data must be bytes.")

    if not isinstance(signature, bytes):
        raise TypeError("Signature must be bytes.")

    validate_public_key(public_key)

    try:

        public_key.verify(
            signature,
            data,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )

        return True

    except InvalidSignature:
        return False


def write_new_file(output_path, data):
    """Save signature without overwriting an existing file."""

    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)

    with destination.open("xb") as file:
        file.write(data)

    return destination


def sign_file(input_path, signature_path, private_key):
    """Sign a file and generate a .cxsig signature file."""

    source = Path(input_path)
    destination = Path(signature_path)

    if not source.is_file():
        raise FileNotFoundError("Original file does not exist.")

    if source.resolve() == destination.resolve():
        raise ValueError("Original and signature files must differ.")

    if destination.suffix.lower() != ".cxsig":
        raise ValueError("Signature file must use .cxsig extension.")

    original_data = source.read_bytes()

    signature = create_signature(
        original_data,
        private_key
    )

    payload = {
        "version": 1,
        "algorithm": "RSA-PSS-SHA256",
        "file_name": source.name,
        "signature": base64.b64encode(signature).decode("ascii")
    }

    signature_container = (
        MAGIC +
        json.dumps(payload).encode("utf-8")
    )

    return write_new_file(
        destination,
        signature_container
    )


def verify_file(input_path, signature_path, public_key):
    """Verify a file against its detached digital signature."""

    source = Path(input_path)
    signature_file = Path(signature_path)

    if not source.is_file():
        raise FileNotFoundError("Original file does not exist.")

    if not signature_file.is_file():
        raise FileNotFoundError("Signature file does not exist.")

    container = signature_file.read_bytes()

    if not container.startswith(MAGIC):
        raise ValueError("Invalid CipherX signature file.")

    try:

        payload = json.loads(
            container[len(MAGIC):].decode("utf-8")
        )

        if payload.get("version") != 1:
            raise ValueError("Unsupported signature version.")

        if payload.get("algorithm") != "RSA-PSS-SHA256":
            raise ValueError("Unsupported signature algorithm.")

        encoded_signature = payload["signature"]

        signature = base64.b64decode(
            encoded_signature,
            validate=True
        )

    except (UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError) as error:
        raise ValueError("Invalid signature metadata.") from error

    original_data = source.read_bytes()

    return verify_signature(
        original_data,
        signature,
        public_key
    )
