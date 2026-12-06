
from pathlib import Path
from uuid import uuid4

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from database.db import get_connection


PROJECT_ROOT = Path(__file__).resolve().parents[1]

KEY_DIR = PROJECT_ROOT / "keys"


def validate_inputs(key_name, password):

    if not isinstance(key_name, str) or not key_name.strip():
        raise ValueError("Please enter a valid key name.")

    if len(key_name.strip()) > 60:
        raise ValueError("Key name must be under 60 characters.")

    if not isinstance(password, str) or len(password) < 8:
        raise ValueError(
            "Private key password must contain at least 8 characters."
        )


def get_key_record(key_id):

    with get_connection() as connection:

        record = connection.execute(
            """
            SELECT *
            FROM key_records
            WHERE key_id = ?
            """,
            (key_id,)
        ).fetchone()

    if record is None:
        raise ValueError("Key record not found.")

    return dict(record)


def resolve_key_path(filename):

    # Only accept simple filenames from the Key Vault database
    if not isinstance(filename, str):
        raise ValueError("Invalid key filename.")

    if Path(filename).name != filename:
        raise ValueError("Invalid key path.")

    return KEY_DIR / filename


def generate_rsa_key_pair(
    key_name,
    password,
    key_size=3072
):
    """Generate an RSA public/private key pair."""

    validate_inputs(key_name, password)

    if key_size not in (2048, 3072, 4096):
        raise ValueError("Unsupported RSA key size.")

    KEY_DIR.mkdir(parents=True, exist_ok=True)

    key_id = uuid4().hex

    private_filename = f"{key_id}_private.pem"
    public_filename = f"{key_id}_public.pem"

    private_path = KEY_DIR / private_filename
    public_path = KEY_DIR / public_filename

    # Generate RSA key pair
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=key_size
    )

    password_bytes = password.encode("utf-8")

    # Protect private key with a password
    private_data = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.BestAvailableEncryption(
            password_bytes
        )
    )

    # Public key can be shared
    public_data = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    private_created = False
    public_created = False

    try:

        with private_path.open("xb") as file:
            private_created = True
            file.write(private_data)

        with public_path.open("xb") as file:
            public_created = True
            file.write(public_data)

        # Save metadata only, never password or private key data
        with get_connection() as connection:

            connection.execute(
                """
                INSERT INTO key_records (
                    key_id,
                    key_name,
                    private_key_file,
                    public_key_file
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    key_id,
                    key_name.strip(),
                    private_filename,
                    public_filename
                )
            )

    except Exception:

        if private_created:
            private_path.unlink(missing_ok=True)

        if public_created:
            public_path.unlink(missing_ok=True)

        raise

    return {
        "key_id": key_id,
        "key_name": key_name.strip(),
        "private_key_path": str(private_path),
        "public_key_path": str(public_path),
        "key_size": key_size
    }


def load_private_key(key_id, password):
    """Load encrypted private key after password verification."""

    if not isinstance(password, str) or not password:
        raise ValueError("A valid password is required.")

    record = get_key_record(key_id)

    private_path = resolve_key_path(
        record["private_key_file"]
    )

    if not private_path.is_file():
        raise FileNotFoundError("Private key file is missing.")

    return serialization.load_pem_private_key(
        private_path.read_bytes(),
        password=password.encode("utf-8")
    )


def load_public_key(key_id):
    """Load the corresponding public key."""

    record = get_key_record(key_id)

    public_path = resolve_key_path(
        record["public_key_file"]
    )

    if not public_path.is_file():
        raise FileNotFoundError("Public key file is missing.")

    return serialization.load_pem_public_key(
        public_path.read_bytes()
    )


def list_key_pairs():
    """Return saved key metadata."""

    with get_connection() as connection:

        records = connection.execute(
            """
            SELECT
                key_id,
                key_name,
                public_key_file,
                created_at
            FROM key_records
            ORDER BY created_at DESC
            """
        ).fetchall()

    return [dict(record) for record in records]


def export_public_key(key_id, destination):
    """Export a public key without overwriting another file."""

    public_key = load_public_key(key_id)

    public_data = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)

    with destination.open("xb") as file:
        file.write(public_data)

    return destination
