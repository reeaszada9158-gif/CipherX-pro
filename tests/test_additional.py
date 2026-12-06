
import unittest

from encryption import caesar, vigenere


class TestCaesar(unittest.TestCase):

    def test_known_example(self):
        self.assertEqual(caesar.encrypt("HELLO", 3), "KHOOR")

    def test_decryption(self):
        original = "Hello, World! 123"

        encrypted = caesar.encrypt(original, 5)
        decrypted = caesar.decrypt(encrypted, 5)

        self.assertEqual(original, decrypted)


class TestVigenere(unittest.TestCase):

    def test_known_example(self):
        result = vigenere.encrypt("ATTACKATDAWN", "LEMON")

        self.assertEqual(result, "LXFOPVEFRNHR")

    def test_decryption(self):
        original = "Attack at Dawn! 123"

        encrypted = vigenere.encrypt(original, "LEMON")
        decrypted = vigenere.decrypt(encrypted, "LEMON")

        self.assertEqual(original, decrypted)

    def test_invalid_key(self):
        with self.assertRaises(ValueError):
            vigenere.encrypt("HELLO", "KEY123")


if __name__ == "__main__":
    unittest.main()
