
import base64
import json
import binascii
from pathlib import Path

from . import monoalphabetic
from . import rail_fence
from . import caesar
from . import vigenere


MAGIC = b"CXC1"
MAX_FILE_SIZE = 5 * 1024 * 1024


def transform_text(text, algorithm, key, decrypt=False):
    """Apply the selected educational classical cipher."""

    algorithm = algorithm.lower()

    if algorithm == "monoalphabetic":
        function = (
            monoalphabetic.decrypt if decrypt
            else monoalphabetic.encrypt
        )
        return function(text, key)

    elif algorithm == "rail fence":
        function = (
            rail_fence.decrypt if decrypt
            else rail_fence.encrypt
        )
        return function(text, int(key))

    elif algorithm == "caesar":
        function = (
            caesar.decrypt if decrypt
            else caesar.encrypt
        )
        return function(text, int(key))

    elif algorithm == "vigenere":
        function = (
            vigenere.decrypt if decrypt
            else vigenere.encrypt
        )
        return function(text, key)

    raise ValueError("Unsupported classical cipher.")


def write_new_file(output_path, data):
    """Save a file without overwriting existing data."""

    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)

    with destination.open("xb") as file:
        file.write(data)

    return destination


def encrypt_file(input_path, output_path, algorithm, key):
    """Encrypt a small file using a classical cipher."""

    source = Path(input_path)
    destination = Path(output_path)

    if not source.is_file():
        raise FileNotFoundError("Source file does not exist.")

    if source.resolve() == destination.resolve():
        raise ValueError("Input and output must be different.")

    if destination.suffix.lower() != ".cxc":
        raise ValueError("Output file must have .cxc extension.")

    if source.stat().st_size > MAX_FILE_SIZE:
        raise ValueError("Classical file limit is 5 MB.")

    original_data = source.read_bytes()

    encoded = base64.b64encode(original_data).decode("ascii")

    encrypted_text = transform_text(
        encoded,
        algorithm,
        key
    )

    payload = {
        "version": 1,
        "algorithm": algorithm.lower(),
        "filename": source.name,
        "ciphertext": encrypted_text
    }

    container = (
        MAGIC +
        json.dumps(payload).encode("utf-8")
    )

    return write_new_file(destination, container)


def decrypt_file(input_path, output_path, key):
    """Restore a file from a CipherX classical container."""

    source = Path(input_path)
    destination = Path(output_path)

    if not source.is_file():
        raise FileNotFoundError("Encrypted file does not exist.")

    if source.resolve() == destination.resolve():
        raise ValueError("Input and output must be different.")

    if source.suffix.lower() != ".cxc":
        raise ValueError("Select a .cxc encrypted file.")

    container = source.read_bytes()

    if not container.startswith(MAGIC):
        raise ValueError("Invalid CipherX classical file.")

    try:
        payload = json.loads(container[len(MAGIC):].decode("utf-8"))

        if payload.get("version") != 1:
            raise ValueError("Unsupported file version.")

        algorithm = payload["algorithm"]
        ciphertext = payload["ciphertext"]

        decoded_text = transform_text(
            ciphertext,
            algorithm,
            key,
            decrypt=True
        )

        original_data = base64.b64decode(
            decoded_text,
            validate=True
        )

    except (
        KeyError,
        TypeError,
        UnicodeDecodeError,
        json.JSONDecodeError,
        binascii.Error
    ) as error:
        raise ValueError("Invalid or incorrectly decrypted file.") from error

    return write_new_file(destination, original_data)


def is_classical_file(data):
    """Identify a CipherX classical encrypted container."""

    return isinstance(data, bytes) and data.startswith(MAGIC)
