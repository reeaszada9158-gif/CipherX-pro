
import tempfile
import unittest

from pathlib import Path

from file_manager.batch_processor import (
    batch_encrypt,
    batch_decrypt
)


PASSWORD = "CipherX_Batch@2026"


class TestBatchProcessing(unittest.TestCase):

    def test_aes_batch_round_trip(self):

        with tempfile.TemporaryDirectory() as temp:

            base = Path(temp)

            source = base / "source"
            encrypted = base / "encrypted"
            restored = base / "restored"

            source.mkdir()

            first = source / "first.txt"
            second = source / "second.txt"

            first.write_bytes(b"First CipherX document")
            second.write_bytes(b"Second CipherX document")

            encryption_results = batch_encrypt(
                [first, second],
                encrypted,
                "AES-GCM",
                PASSWORD
            )

            self.assertEqual(
                [r["status"] for r in encryption_results],
                ["SUCCESS", "SUCCESS"]
            )

            encrypted_files = [
                r["output"] for r in encryption_results
            ]

            decryption_results = batch_decrypt(
                encrypted_files,
                restored,
                PASSWORD
            )

            self.assertEqual(
                [r["status"] for r in decryption_results],
                ["SUCCESS", "SUCCESS"]
            )

            self.assertEqual(
                (restored / "first.txt").read_bytes(),
                first.read_bytes()
            )

            self.assertEqual(
                (restored / "second.txt").read_bytes(),
                second.read_bytes()
            )

    def test_classical_batch_round_trip(self):

        with tempfile.TemporaryDirectory() as temp:

            base = Path(temp)

            original = base / "notes.txt"
            encrypted = base / "encrypted"
            restored = base / "restored"

            original.write_text(
                "CipherX Batch Processing Test",
                encoding="utf-8"
            )

            result = batch_encrypt(
                [original],
                encrypted,
                "Caesar",
                "5"
            )

            self.assertEqual(result[0]["status"], "SUCCESS")

            restored_result = batch_decrypt(
                [result[0]["output"]],
                restored,
                "5"
            )

            self.assertEqual(
                restored_result[0]["status"],
                "SUCCESS"
            )

            self.assertEqual(
                (restored / "notes.txt").read_text(encoding="utf-8"),
                original.read_text(encoding="utf-8")
            )

    def test_batch_handles_missing_file(self):

        with tempfile.TemporaryDirectory() as temp:

            base = Path(temp)

            result = batch_encrypt(
                [base / "missing.txt"],
                base / "output",
                "AES-GCM",
                PASSWORD
            )

            self.assertEqual(result[0]["status"], "FAILED")


if __name__ == "__main__":
    unittest.main()
