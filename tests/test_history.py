
import unittest

from database.db import initialize_database
from database.history import (
    log_operation,
    get_recent_operations
)


class TestCipherXHistory(unittest.TestCase):

    def test_history_record(self):

        initialize_database()

        log_operation(
            file_name="sample_test.txt",
            operation="ENCRYPT",
            algorithm="AES-GCM",
            status="SUCCESS",
            duration_ms=125.5
        )

        records = get_recent_operations(10)

        self.assertGreaterEqual(len(records), 1)

        latest = records[0]

        self.assertEqual(
            latest["file_name"],
            "sample_test.txt"
        )

        self.assertEqual(
            latest["algorithm"],
            "AES-GCM"
        )

        self.assertEqual(
            latest["status"],
            "SUCCESS"
        )


if __name__ == "__main__":
    unittest.main()
