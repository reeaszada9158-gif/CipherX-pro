
from database.db import get_connection


def log_operation(
    file_name,
    operation,
    algorithm,
    status,
    duration_ms=None
):
    """Save an encryption or decryption activity."""

    allowed_operations = {
        "ENCRYPT",
        "DECRYPT",
        "VERIFY"
    }

    if operation not in allowed_operations:
        raise ValueError("Invalid operation type.")

    with get_connection() as connection:

        connection.execute(
            """
            INSERT INTO activity_history (
                file_name,
                operation,
                algorithm,
                status,
                duration_ms
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                str(file_name),
                operation,
                str(algorithm),
                str(status),
                duration_ms
            )
        )


def get_recent_operations(limit=20):
    """Retrieve the latest activity records."""

    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("Limit must be a positive integer.")

    with get_connection() as connection:

        records = connection.execute(
            """
            SELECT
                id,
                file_name,
                operation,
                algorithm,
                status,
                duration_ms,
                created_at
            FROM activity_history
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

    return [dict(record) for record in records]


def clear_history():
    """Remove all activity history records."""

    with get_connection() as connection:
        connection.execute(
            "DELETE FROM activity_history"
        )
