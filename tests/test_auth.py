
import tempfile
import unittest

from pathlib import Path

import database.db as db
import security.auth_manager as auth_manager

from security.password_checker import evaluate_password


STRONG_PASSWORD = "CipherX!Project-2026-Strong"


class TestCipherXAuthentication(unittest.TestCase):

    def setUp(self):

        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)

        self.old_db_path = db.DB_PATH
        self.old_master_key_path = auth_manager.APP_MASTER_KEY_PATH

        db.DB_PATH = self.base / "test.db"

        auth_manager.APP_MASTER_KEY_PATH = (
            self.base / "test_totp_master.key"
        )

        db.initialize_database()

        auth_manager.register_user(
            "testuser",
            STRONG_PASSWORD
        )

    def tearDown(self):

        db.DB_PATH = self.old_db_path

        auth_manager.APP_MASTER_KEY_PATH = (
            self.old_master_key_path
        )

        self.temp.cleanup()

    def test_successful_login(self):

        result = auth_manager.authenticate(
            "testuser",
            STRONG_PASSWORD
        )

        self.assertTrue(result["authenticated"])
        self.assertEqual(result["username"], "testuser")
        self.assertFalse(result["two_factor_enabled"])

    def test_wrong_password(self):

        with self.assertRaises(ValueError):

            auth_manager.authenticate(
                "testuser",
                "IncorrectPassword!123"
            )

    def test_weak_password_rejected(self):

        with self.assertRaises(ValueError):

            auth_manager.register_user(
                "weakuser",
                "12345"
            )

    def test_duplicate_username_rejected(self):

        with self.assertRaises(ValueError):

            auth_manager.register_user(
                "TESTUSER",
                STRONG_PASSWORD
            )

    def test_two_factor_setup_and_login(self):

        setup = auth_manager.begin_totp_setup(
            "testuser",
            STRONG_PASSWORD
        )

        secret = setup["secret"]

        code = auth_manager.generate_totp_code(secret)

        self.assertTrue(
            auth_manager.confirm_totp_setup(
                "testuser",
                STRONG_PASSWORD,
                code
            )
        )

        result = auth_manager.authenticate(
            "testuser",
            STRONG_PASSWORD,
            code
        )

        self.assertTrue(result["authenticated"])
        self.assertTrue(result["two_factor_enabled"])

    def test_wrong_two_factor_code_rejected(self):

        setup = auth_manager.begin_totp_setup(
            "testuser",
            STRONG_PASSWORD
        )

        code = auth_manager.generate_totp_code(
            setup["secret"]
        )

        auth_manager.confirm_totp_setup(
            "testuser",
            STRONG_PASSWORD,
            code
        )

        wrong_code = "000000" if code != "000000" else "000001"

        with self.assertRaises(ValueError):

            auth_manager.authenticate(
                "testuser",
                STRONG_PASSWORD,
                wrong_code
            )

    def test_disable_two_factor(self):

        setup = auth_manager.begin_totp_setup(
            "testuser",
            STRONG_PASSWORD
        )

        code = auth_manager.generate_totp_code(
            setup["secret"]
        )

        auth_manager.confirm_totp_setup(
            "testuser",
            STRONG_PASSWORD,
            code
        )

        self.assertTrue(
            auth_manager.disable_totp(
                "testuser",
                STRONG_PASSWORD,
                auth_manager.generate_totp_code(
                    setup["secret"]
                )
            )
        )

        result = auth_manager.authenticate(
            "testuser",
            STRONG_PASSWORD
        )

        self.assertTrue(result["authenticated"])
        self.assertFalse(result["two_factor_enabled"])

    def test_password_strength_checker(self):

        result = evaluate_password(
            STRONG_PASSWORD,
            "testuser"
        )

        self.assertEqual(result["strength"], "Strong")
        self.assertGreaterEqual(result["score"], 8)


if __name__ == "__main__":
    unittest.main()
