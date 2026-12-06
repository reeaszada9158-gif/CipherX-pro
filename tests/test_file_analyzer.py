import hashlib

from file_manager.file_analyzer import analyze_file, format_file_size


def test_analyze_file_returns_metadata_and_sha256(tmp_path):
    sample = tmp_path / "example.txt"
    sample.write_bytes(b"CipherX test data")

    report = analyze_file(sample)

    assert report["file_name"] == "example.txt"
    assert report["extension"] == ".txt"
    assert report["size_bytes"] == len(b"CipherX test data")
    assert report["sha256"] == hashlib.sha256(b"CipherX test data").hexdigest()
    assert report["algorithm"] == "SHA-256"


def test_format_file_size():
    assert format_file_size(100) == "100 B"
    assert format_file_size(1024) == "1.00 KB"
