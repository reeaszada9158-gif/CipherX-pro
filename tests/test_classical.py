
import unittest
from encryption import monoalphabetic, rail_fence

KEY = "QWERTYUIOPASDFGHJKLZXCVBNM"


class TestMonoalphabetic(unittest.TestCase):

    def test_encryption_decryption(self):
        text = "CipherX File Security 123!"
        encrypted = monoalphabetic.encrypt(text, KEY)
        decrypted = monoalphabetic.decrypt(encrypted, KEY)

        self.assertEqual(text, decrypted)
        self.assertNotEqual(text, encrypted)

    def test_invalid_key(self):
        with self.assertRaises(ValueError):
            monoalphabetic.encrypt("HELLO", "ABC")


class TestRailFence(unittest.TestCase):

    def test_encryption_decryption(self):
        text = "WE ARE DISCOVERED. FLEE AT ONCE!"
        encrypted = rail_fence.encrypt(text, 3)
        decrypted = rail_fence.decrypt(encrypted, 3)

        self.assertEqual(text, decrypted)
        self.assertNotEqual(text, encrypted)

    def test_one_rail(self):
        text = "CIPHERX"
        encrypted = rail_fence.encrypt(text, 1)

        self.assertEqual(text, encrypted)
        self.assertEqual(text, rail_fence.decrypt(encrypted, 1))

    def test_more_rails(self):
        text = "ABC"
        encrypted = rail_fence.encrypt(text, 5)

        self.assertEqual(text, rail_fence.decrypt(encrypted, 5))

    def test_invalid_rails(self):
        with self.assertRaises(ValueError):
            rail_fence.encrypt("HELLO", 0)


if __name__ == "__main__":
    unittest.main()
