
import tempfile
import unittest

from pathlib import Path

from encryption.classical_file import (
    encrypt_file,
    decrypt_file,
    is_classical_file
)


class TestClassicalFile(unittest.TestCase):

    def test_all_four_algorithms(self):

        cases = [
            ("monoalphabetic", "QWERTYUIOPASDFGHJKLZXCVBNM"),
            ("rail fence", 3),
            ("caesar", 5),
            ("vigenere", "LEMON")
        ]

        for algorithm, key in cases:

            with self.subTest(algorithm=algorithm):

                with tempfile.TemporaryDirectory() as temp:

                    folder = Path(temp)

                    original = folder / "document.txt"
                    encrypted = folder / "document.cxc"
                    restored = folder / "restored.txt"

                    data = b"CipherX file encryption test 123!"
                    original.write_bytes(data)

                    encrypt_file(
                        original,
                        encrypted,
                        algorithm,
                        key
                    )

                    self.assertTrue(
                        is_classical_file(encrypted.read_bytes())
                    )

                    decrypt_file(
                        encrypted,
                        restored,
                        key
                    )

                    self.assertEqual(
                        restored.read_bytes(),
                        data
                    )

    def test_invalid_file(self):

        with tempfile.TemporaryDirectory() as temp:

            folder = Path(temp)
            invalid = folder / "wrong.cxc"
            output = folder / "restored.txt"

            invalid.write_bytes(b"INVALID")

            with self.assertRaises(ValueError):
                decrypt_file(invalid, output, "LEMON")


if __name__ == "__main__":
    unittest.main()
