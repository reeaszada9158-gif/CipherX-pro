
import hashlib
import tempfile
import unittest

from pathlib import Path

from security.integrity_checker import (
    calculate_sha256,
    verify_sha256,
    get_file_integrity_report
)


class TestIntegrityChecker(unittest.TestCase):

    def test_correct_hash(self):

        with tempfile.TemporaryDirectory() as temp:

            file_path = Path(temp) / "sample.txt"
            data = b"CipherX File Integrity Test"

            file_path.write_bytes(data)

            expected = hashlib.sha256(data).hexdigest()

            self.assertEqual(
                calculate_sha256(file_path),
                expected
            )

            self.assertTrue(
                verify_sha256(file_path, expected)
            )

    def test_modified_file(self):

        with tempfile.TemporaryDirectory() as temp:

            file_path = Path(temp) / "sample.txt"

            file_path.write_bytes(b"Original Data")

            original_hash = calculate_sha256(file_path)

            file_path.write_bytes(b"Modified Data")

            self.assertFalse(
                verify_sha256(file_path, original_hash)
            )

    def test_invalid_hash(self):

        with tempfile.TemporaryDirectory() as temp:

            file_path = Path(temp) / "sample.txt"
            file_path.write_bytes(b"Test")

            with self.assertRaises(ValueError):

                verify_sha256(file_path, "INVALID")

    def test_file_report(self):

        with tempfile.TemporaryDirectory() as temp:

            file_path = Path(temp) / "report.txt"
            file_path.write_bytes(b"CipherX Report")

            report = get_file_integrity_report(file_path)

            self.assertEqual(
                report["algorithm"],
                "SHA-256"
            )

            self.assertEqual(
                report["file_name"],
                "report.txt"
            )

            self.assertEqual(
                report["file_size"],
                len(b"CipherX Report")
            )

            self.assertEqual(
                len(report["sha256"]),
                64
            )

    def test_missing_file(self):

        with tempfile.TemporaryDirectory() as temp:

            missing = Path(temp) / "missing.txt"

            with self.assertRaises(FileNotFoundError):
                calculate_sha256(missing)


if __name__ == "__main__":
    unittest.main()
