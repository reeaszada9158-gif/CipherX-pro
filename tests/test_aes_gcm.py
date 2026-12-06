
import unittest
import tempfile

from pathlib import Path

from encryption.aes_gcm import (
    encrypt_bytes,
    decrypt_bytes,
    encrypt_file,
    decrypt_file,
    is_cipherx_file
)


PASSWORD = "CipherX@2026_Secure"


class TestAESGCM(unittest.TestCase):

    def test_encryption_and_decryption(self):

        original = b"CipherX Advanced File Security 123!"

        encrypted = encrypt_bytes(original, PASSWORD)
        decrypted = decrypt_bytes(encrypted, PASSWORD)

        self.assertNotEqual(original, encrypted)
        self.assertEqual(original, decrypted)

    def test_cipherx_file_header(self):

        encrypted = encrypt_bytes(b"Test Data", PASSWORD)

        self.assertTrue(is_cipherx_file(encrypted))

    def test_wrong_password(self):

        encrypted = encrypt_bytes(b"Secret Document", PASSWORD)

        with self.assertRaises(ValueError):
            decrypt_bytes(encrypted, "WrongPassword123")

    def test_modified_file(self):

        encrypted = bytearray(
            encrypt_bytes(b"Important Data", PASSWORD)
        )

        encrypted[-1] ^= 1

        with self.assertRaises(ValueError):
            decrypt_bytes(bytes(encrypted), PASSWORD)

    def test_invalid_format(self):

        with self.assertRaises(ValueError):
            decrypt_bytes(b"Not a CipherX file", PASSWORD)

    def test_file_encryption_workflow(self):

        with tempfile.TemporaryDirectory() as temp:

            folder = Path(temp)

            original_file = folder / "document.txt"
            encrypted_file = folder / "document.txt.cxf"
            restored_file = folder / "restored.txt"

            original_data = b"CipherX file encryption test"

            original_file.write_bytes(original_data)

            encrypt_file(
                original_file,
                encrypted_file,
                PASSWORD
            )

            self.assertTrue(encrypted_file.exists())
            self.assertEqual(original_file.read_bytes(), original_data)

            decrypt_file(
                encrypted_file,
                restored_file,
                PASSWORD
            )

            self.assertEqual(
                restored_file.read_bytes(),
                original_data
            )

    def test_no_overwrite(self):

        with tempfile.TemporaryDirectory() as temp:

            folder = Path(temp)

            source = folder / "sample.txt"
            output = folder / "sample.txt.cxf"

            source.write_bytes(b"Test file")
            output.write_bytes(b"Existing file")

            with self.assertRaises(FileExistsError):
                encrypt_file(source, output, PASSWORD)

            self.assertEqual(output.read_bytes(), b"Existing file")


if __name__ == "__main__":
    unittest.main()
