
from pathlib import Path

from file_manager.batch_processor import (
    batch_encrypt,
    batch_decrypt
)


def validate_folders(input_folder, output_folder):
    """Validate source and destination folders."""

    source = Path(input_folder).expanduser().resolve()
    destination = Path(output_folder).expanduser().resolve()

    if not source.exists() or not source.is_dir():
        raise NotADirectoryError("Source folder does not exist.")

    # Source and destination must not overlap
    if (
        source == destination
        or source in destination.parents
        or destination in source.parents
    ):
        raise ValueError(
            "Source and output folders must be separate."
        )

    return source, destination


def collect_files(source):
    """Collect files recursively without following directory symlinks."""

    return sorted(
        path
        for path in source.rglob("*")
        if path.is_file() and not path.is_symlink()
    )


def folder_encrypt(input_folder, output_folder, algorithm, key):
    """Encrypt supported files while preserving folder structure."""

    source, destination = validate_folders(
        input_folder,
        output_folder
    )

    files = collect_files(source)

    if not files:
        raise ValueError("The selected folder contains no files.")

    results = []

    for file_path in files:

        if file_path.suffix.lower() in (".cxf", ".cxc"):

            results.append({
                "source": str(file_path),
                "output": None,
                "status": "SKIPPED",
                "message": "File is already encrypted."
            })

            continue

        relative_path = file_path.relative_to(source)

        output_subfolder = (
            destination / relative_path.parent
        )

        # Encrypt one file at a time and preserve its location
        result = batch_encrypt(
            [file_path],
            output_subfolder,
            algorithm,
            key
        )

        results.extend(result)

    return results


def folder_decrypt(input_folder, output_folder, password):
    """Decrypt CipherX files while preserving folder structure."""

    source, destination = validate_folders(
        input_folder,
        output_folder
    )

    files = collect_files(source)

    if not files:
        raise ValueError("The selected folder contains no files.")

    results = []

    for file_path in files:

        if file_path.suffix.lower() not in (".cxf", ".cxc"):

            results.append({
                "source": str(file_path),
                "output": None,
                "status": "SKIPPED",
                "message": "Not a CipherX encrypted file."
            })

            continue

        relative_path = file_path.relative_to(source)

        output_subfolder = (
            destination / relative_path.parent
        )

        result = batch_decrypt(
            [file_path],
            output_subfolder,
            password
        )

        results.extend(result)

    return results
