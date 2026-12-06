
import tempfile
import unittest

from pathlib import Path

from cryptography.hazmat.primitives.asymmetric import rsa

from encryption.hybrid import (
    encrypt_bytes,
    decrypt_bytes,
    encrypt_file,
    decrypt_file,
    is_hybrid_file
)


class TestHybridEncryption(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        # Main recipient key pair
        cls.private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )

        cls.public_key = cls.private_key.public_key()

        # Different key pair for wrong-key testing
        cls.other_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )

    def test_encryption_and_decryption(self):

        original = b"CipherX RSA and AES Hybrid Encryption!"

        encrypted = encrypt_bytes(
            original,
            self.public_key
        )

        decrypted = decrypt_bytes(
            encrypted,
            self.private_key
        )

        self.assertNotEqual(original, encrypted)
        self.assertEqual(original, decrypted)
        self.assertTrue(is_hybrid_file(encrypted))

    def test_wrong_private_key(self):

        encrypted = encrypt_bytes(
            b"Confidential File",
            self.public_key
        )

        with self.assertRaises(ValueError):

            decrypt_bytes(
                encrypted,
                self.other_private_key
            )

    def test_modified_file(self):

        encrypted = bytearray(
            encrypt_bytes(
                b"Important CipherX Data",
                self.public_key
            )
        )

        encrypted[-1] ^= 1

        with self.assertRaises(ValueError):

            decrypt_bytes(
                bytes(encrypted),
                self.private_key
            )

    def test_invalid_format(self):

        with self.assertRaises(ValueError):

            decrypt_bytes(
                b"Invalid Hybrid File",
                self.private_key
            )

    def test_file_encryption_workflow(self):

        with tempfile.TemporaryDirectory() as temp:

            folder = Path(temp)

            original = folder / "document.txt"
            encrypted = folder / "document.txt.cxh"
            restored = folder / "restored.txt"

            original_data = b"CipherX Hybrid File Testing"

            original.write_bytes(original_data)

            encrypt_file(
                original,
                encrypted,
                self.public_key
            )

            self.assertTrue(encrypted.exists())

            decrypt_file(
                encrypted,
                restored,
                self.private_key
            )

            self.assertEqual(
                restored.read_bytes(),
                original_data
            )

    def test_existing_output_is_not_overwritten(self):

        with tempfile.TemporaryDirectory() as temp:

            folder = Path(temp)

            original = folder / "document.txt"
            encrypted = folder / "document.cxh"

            original.write_bytes(b"Test data")
            encrypted.write_bytes(b"Existing output")

            with self.assertRaises(FileExistsError):

                encrypt_file(
                    original,
                    encrypted,
                    self.public_key
                )

            self.assertEqual(
                encrypted.read_bytes(),
                b"Existing output"
            )


if __name__ == "__main__":
    unittest.main()
