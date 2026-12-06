
import time
from pathlib import Path

from encryption import aes_gcm, classical_file


CLASSICAL_ALGORITHMS = {
    "monoalphabetic": "monoalphabetic",
    "rail fence": "rail fence",
    "caesar": "caesar",
    "vigenere": "vigenere"
}


def prepare_output_directory(output_dir):
    """Create and validate the destination directory."""

    directory = Path(output_dir).expanduser()
    directory.mkdir(parents=True, exist_ok=True)

    if not directory.is_dir():
        raise NotADirectoryError("Invalid output directory.")

    return directory


def unique_destination(directory, filename):
    """Generate a non-existing output filename."""

    destination = directory / filename

    if not destination.exists():
        return destination

    original = Path(filename)
    counter = 1

    while True:
        candidate = directory / (
            f"{original.stem}_{counter}{original.suffix}"
        )

        if not candidate.exists():
            return candidate

        counter += 1


def batch_encrypt(file_paths, output_dir, algorithm, key):
    """Encrypt multiple files using the selected algorithm."""

    algorithm = algorithm.strip().lower()

    if algorithm != "aes-gcm" and algorithm not in CLASSICAL_ALGORITHMS:
        raise ValueError("Unsupported encryption algorithm.")

    directory = prepare_output_directory(output_dir)
    results = []

    for file_path in file_paths:

        source = Path(file_path).expanduser()
        start_time = time.perf_counter()

        try:
            if not source.is_file():
                raise FileNotFoundError(
                    f"File not found: {source}"
                )

            if source.suffix.lower() in (".cxf", ".cxc"):
                raise ValueError(
                    "This file is already a CipherX encrypted file."
                )

            if algorithm == "aes-gcm":

                destination = unique_destination(
                    directory,
                    source.name + ".cxf"
                )

                aes_gcm.encrypt_file(
                    source,
                    destination,
                    key
                )

                display_algorithm = "AES-GCM"

            else:

                cipher_key = key

                if algorithm in ("rail fence", "caesar"):
                    try:
                        cipher_key = int(key)
                    except ValueError as error:
                        raise ValueError(
                            "Rail count and Caesar shift must be integers."
                        ) from error

                destination = unique_destination(
                    directory,
                    source.name + ".cxc"
                )

                classical_file.encrypt_file(
                    source,
                    destination,
                    algorithm,
                    cipher_key
                )

                display_algorithm = algorithm.title()

            duration = (
                time.perf_counter() - start_time
            ) * 1000

            results.append({
                "source": str(source),
                "output": str(destination),
                "algorithm": display_algorithm,
                "status": "SUCCESS",
                "duration_ms": round(duration, 2),
                "message": "Encryption completed."
            })

        except Exception as error:

            results.append({
                "source": str(source),
                "output": None,
                "algorithm": algorithm,
                "status": "FAILED",
                "duration_ms": None,
                "message": str(error)
            })

    return results


def batch_decrypt(file_paths, output_dir, password):
    """Decrypt multiple CipherX files."""

    directory = prepare_output_directory(output_dir)
    results = []

    for file_path in file_paths:

        source = Path(file_path).expanduser()
        start_time = time.perf_counter()

        try:
            if not source.is_file():
                raise FileNotFoundError(
                    f"File not found: {source}"
                )

            extension = source.suffix.lower()

            if extension == ".cxf":

                algorithm = "AES-GCM"
                output_name = source.stem

            elif extension == ".cxc":

                algorithm = "Classical cipher"
                output_name = source.stem

            else:
                raise ValueError(
                    "Only .cxf and .cxc files are supported."
                )

            destination = unique_destination(
                directory,
                output_name
            )

            if extension == ".cxf":

                aes_gcm.decrypt_file(
                    source,
                    destination,
                    password
                )

            else:

                classical_file.decrypt_file(
                    source,
                    destination,
                    password
                )

            duration = (
                time.perf_counter() - start_time
            ) * 1000

            results.append({
                "source": str(source),
                "output": str(destination),
                "algorithm": algorithm,
                "status": "SUCCESS",
                "duration_ms": round(duration, 2),
                "message": "Decryption completed."
            })

        except Exception as error:

            results.append({
                "source": str(source),
                "output": None,
                "algorithm": "AUTO-DETECTED",
                "status": "FAILED",
                "duration_ms": None,
                "message": str(error)
            })

    return results
