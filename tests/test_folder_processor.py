
import tempfile
import unittest

from pathlib import Path

from file_manager.folder_processor import (
    folder_encrypt,
    folder_decrypt
)


PASSWORD = "CipherX_Folder@2026"


class TestFolderProcessor(unittest.TestCase):

    def test_aes_folder_round_trip(self):

        with tempfile.TemporaryDirectory() as temp:

            base = Path(temp)

            source = base / "source"
            encrypted = base / "encrypted"
            restored = base / "restored"

            # Create nested folders
            (source / "documents").mkdir(parents=True)
            (source / "images").mkdir(parents=True)

            first = source / "documents" / "notes.txt"
            second = source / "images" / "picture.bin"

            first.write_bytes(b"CipherX folder test")
            second.write_bytes(bytes([0, 10, 20, 30, 255]))

            original_first = first.read_bytes()
            original_second = second.read_bytes()

            # Encrypt entire folder
            results = folder_encrypt(
                source,
                encrypted,
                "AES-GCM",
                PASSWORD
            )

            self.assertEqual(len(results), 2)

            self.assertTrue(
                all(r["status"] == "SUCCESS" for r in results)
            )

            # Decrypt entire encrypted folder
            restored_results = folder_decrypt(
                encrypted,
                restored,
                PASSWORD
            )

            self.assertEqual(len(restored_results), 2)

            self.assertTrue(
                all(r["status"] == "SUCCESS" for r in restored_results)
            )

            # Check original folder structure and contents
            self.assertEqual(
                (restored / "documents" / "notes.txt").read_bytes(),
                original_first
            )

            self.assertEqual(
                (restored / "images" / "picture.bin").read_bytes(),
                original_second
            )

    def test_classical_folder_encryption(self):

        with tempfile.TemporaryDirectory() as temp:

            base = Path(temp)

            source = base / "source"
            encrypted = base / "encrypted"
            restored = base / "restored"

            source.mkdir()

            original = source / "notes.txt"
            original.write_text("CipherX folder demo")

            results = folder_encrypt(
                source,
                encrypted,
                "Caesar",
                "5"
            )

            self.assertEqual(
                results[0]["status"],
                "SUCCESS"
            )

            restored_results = folder_decrypt(
                encrypted,
                restored,
                "5"
            )

            self.assertEqual(
                restored_results[0]["status"],
                "SUCCESS"
            )

            self.assertEqual(
                (restored / "notes.txt").read_text(),
                original.read_text()
            )

    def test_overlapping_folders_rejected(self):

        with tempfile.TemporaryDirectory() as temp:

            base = Path(temp)

            source = base / "source"
            output = source / "output"

            source.mkdir()

            with self.assertRaises(ValueError):
                folder_encrypt(
                    source,
                    output,
                    "AES-GCM",
                    PASSWORD
                )


if __name__ == "__main__":
    unittest.main()
