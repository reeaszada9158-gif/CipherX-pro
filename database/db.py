
import sqlite3
from pathlib import Path
from contextlib import contextmanager


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "cipherx.db"


@contextmanager
def get_connection():
    """Open and manage a SQLite database connection."""

    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def initialize_database():
    """Create all CipherX database tables."""

    with get_connection() as connection:

        # Encryption and decryption history
        connection.execute("""
            CREATE TABLE IF NOT EXISTS activity_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name TEXT NOT NULL,
                operation TEXT NOT NULL,
                algorithm TEXT NOT NULL,
                status TEXT NOT NULL,
                duration_ms REAL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # RSA Key Vault metadata
        connection.execute("""
            CREATE TABLE IF NOT EXISTS key_records (
                key_id TEXT PRIMARY KEY,
                key_name TEXT NOT NULL,
                private_key_file TEXT NOT NULL,
                public_key_file TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # User authentication and 2FA
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                username TEXT NOT NULL COLLATE NOCASE UNIQUE,

                password_salt BLOB NOT NULL,
                password_hash BLOB NOT NULL,

                totp_enabled INTEGER NOT NULL DEFAULT 0,

                totp_nonce BLOB,
                totp_secret_encrypted BLOB,

                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

    print("CipherX database initialized successfully!")


if __name__ == "__main__":
    initialize_database()
    print(f"Database location: {DB_PATH}")
