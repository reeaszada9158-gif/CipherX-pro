
import tempfile
import unittest

from pathlib import Path

from cryptography.hazmat.primitives.asymmetric import rsa

from security.digital_signature import (
    create_signature,
    verify_signature,
    sign_file,
    verify_file
)


class TestDigitalSignature(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )

        cls.public_key = cls.private_key.public_key()

        cls.other_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )

    def test_create_and_verify_signature(self):

        data = b"CipherX digital signature test"

        signature = create_signature(
            data,
            self.private_key
        )

        self.assertTrue(
            verify_signature(
                data,
                signature,
                self.public_key
            )
        )

    def test_modified_data(self):

        data = b"Original CipherX data"

        signature = create_signature(
            data,
            self.private_key
        )

        modified_data = b"Modified CipherX data"

        self.assertFalse(
            verify_signature(
                modified_data,
                signature,
                self.public_key
            )
        )

    def test_wrong_public_key(self):

        data = b"Important file"

        signature = create_signature(
            data,
            self.private_key
        )

        self.assertFalse(
            verify_signature(
                data,
                signature,
                self.other_private_key.public_key()
            )
        )

    def test_file_signing_workflow(self):

        with tempfile.TemporaryDirectory() as temp:

            folder = Path(temp)

            original = folder / "document.txt"
            signature = folder / "document.cxsig"

            original.write_bytes(b"CipherX File Authenticity Test")

            sign_file(
                original,
                signature,
                self.private_key
            )

            self.assertTrue(signature.exists())

            self.assertTrue(
                verify_file(
                    original,
                    signature,
                    self.public_key
                )
            )

    def test_modified_file_fails_verification(self):

        with tempfile.TemporaryDirectory() as temp:

            folder = Path(temp)

            original = folder / "document.txt"
            signature = folder / "document.cxsig"

            original.write_bytes(b"Original information")

            sign_file(
                original,
                signature,
                self.private_key
            )

            original.write_bytes(b"Changed information")

            self.assertFalse(
                verify_file(
                    original,
                    signature,
                    self.public_key
                )
            )


if __name__ == "__main__":
    unittest.main()
