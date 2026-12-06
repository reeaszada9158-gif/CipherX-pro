
import tempfile
import unittest

from pathlib import Path

import database.db as db
import security.key_manager as key_manager

from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization


PASSWORD = "CipherX_Test@2026"


class TestKeyManager(unittest.TestCase):

    def setUp(self):

        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)

        self.old_db_path = db.DB_PATH
        self.old_key_dir = key_manager.KEY_DIR

        db.DB_PATH = self.base / "test.db"
        key_manager.KEY_DIR = self.base / "keys"

        db.initialize_database()

    def tearDown(self):

        db.DB_PATH = self.old_db_path
        key_manager.KEY_DIR = self.old_key_dir

        self.temp.cleanup()

    def create_key(self):

        return key_manager.generate_rsa_key_pair(
            "Test Recipient",
            PASSWORD,
            key_size=2048
        )

    def test_generate_key_pair(self):

        result = self.create_key()

        self.assertTrue(
            Path(result["private_key_path"]).is_file()
        )

        self.assertTrue(
            Path(result["public_key_path"]).is_file()
        )

        records = key_manager.list_key_pairs()

        self.assertEqual(len(records), 1)
        self.assertEqual(
            records[0]["key_name"],
            "Test Recipient"
        )

    def test_load_public_and_private_keys(self):

        result = self.create_key()

        private_key = key_manager.load_private_key(
            result["key_id"],
            PASSWORD
        )

        public_key = key_manager.load_public_key(
            result["key_id"]
        )

        self.assertIsInstance(
            private_key,
            rsa.RSAPrivateKey
        )

        self.assertIsInstance(
            public_key,
            rsa.RSAPublicKey
        )

    def test_wrong_password_rejected(self):

        result = self.create_key()

        with self.assertRaises(ValueError):

            key_manager.load_private_key(
                result["key_id"],
                "WrongPassword123"
            )

    def test_public_key_export(self):

        result = self.create_key()

        export_path = self.base / "shared_public.pem"

        key_manager.export_public_key(
            result["key_id"],
            export_path
        )

        loaded = serialization.load_pem_public_key(
            export_path.read_bytes()
        )

        self.assertIsInstance(
            loaded,
            rsa.RSAPublicKey
        )

    def test_short_password_rejected(self):

        with self.assertRaises(ValueError):

            key_manager.generate_rsa_key_pair(
                "Invalid Key",
                "123",
                key_size=2048
            )


if __name__ == "__main__":
    unittest.main()
