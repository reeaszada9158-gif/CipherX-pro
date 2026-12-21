import unittest

from encryption.text_crypto import encrypt_text, decrypt_text


PASSWORD = "CipherX@2026_Secure"


class TestTextCrypto(unittest.TestCase):
    def test_encrypts_and_decrypts_text(self):
        original = "Secret message\nSecond line"
        encrypted = encrypt_text(original, PASSWORD)

        self.assertTrue(encrypted.startswith("CIPHERX-TEXT:"))
        self.assertNotIn(original, encrypted)
        self.assertEqual(decrypt_text(encrypted, PASSWORD), original)

    def test_unicode_text_round_trip(self):
        original = "Hello, \u0633\u0644\u0645! \u2714"
        encrypted = encrypt_text(original, PASSWORD)
        self.assertEqual(decrypt_text(encrypted, PASSWORD), original)

    def test_wrong_password(self):
        encrypted = encrypt_text("Private text", PASSWORD)
        with self.assertRaises(ValueError):
            decrypt_text(encrypted, "WrongPassword123")

    def test_rejects_invalid_cipher_text(self):
        with self.assertRaises(ValueError):
            decrypt_text("not-cipherx-text", PASSWORD)

    def test_rejects_empty_text(self):
        with self.assertRaises(ValueError):
            encrypt_text("", PASSWORD)


if __name__ == "__main__":
    unittest.main()
