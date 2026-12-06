
import base64
import hashlib
import hmac
import os
import re
import secrets
import struct
import time

from pathlib import Path
from urllib.parse import quote

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

from database.db import get_connection
from security.password_checker import require_strong_password


# Local master key protects TOTP secrets stored in SQLite.
PROJECT_ROOT = Path(__file__).resolve().parents[1]

APP_MASTER_KEY_PATH = (
    PROJECT_ROOT / "data" / "cipherx_totp_master.key"
)

SCRYPT_N = 2**14
SCRYPT_R = 8
SCRYPT_P = 1

PASSWORD_KEY_SIZE = 32
SALT_SIZE = 16
NONCE_SIZE = 12


# ==================================================
# PASSWORD KEY DERIVATION
# ==================================================

def derive_password_key(password, salt):
    """Derive a password verification key using Scrypt."""

    if not isinstance(password, str) or not password:
        raise ValueError("Password cannot be empty.")

    kdf = Scrypt(
        salt=salt,
        length=PASSWORD_KEY_SIZE,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P
    )

    return kdf.derive(password.encode("utf-8"))


def get_user(username):
    """Find an account without returning sensitive fields to the GUI."""

    with get_connection() as connection:

        record = connection.execute(
            """
            SELECT *
            FROM users
            WHERE username = ? COLLATE NOCASE
            """,
            (username.strip(),)
        ).fetchone()

    return dict(record) if record else None


def verify_password(user, password):
    """Verify a password and return its derived key internally."""

    derived_key = derive_password_key(
        password,
        user["password_salt"]
    )

    valid = hmac.compare_digest(
        derived_key,
        user["password_hash"]
    )

    if not valid:
        raise ValueError("Invalid username or password.")

    return derived_key


# ==================================================
# REGISTRATION
# ==================================================

def register_user(username, password):
    """Create a new CipherX user account."""

    if not isinstance(username, str):
        raise TypeError("Username must be text.")

    username = username.strip()

    if not re.fullmatch(r"[A-Za-z0-9_.-]{3,32}", username):
        raise ValueError(
            "Username must be 3–32 characters and use only "
            "letters, numbers, dots, underscores or hyphens."
        )

    require_strong_password(password, username)

    salt = os.urandom(SALT_SIZE)

    password_hash = derive_password_key(
        password,
        salt
    )

    try:

        with get_connection() as connection:

            connection.execute(
                """
                INSERT INTO users (
                    username,
                    password_salt,
                    password_hash
                )
                VALUES (?, ?, ?)
                """,
                (username, salt, password_hash)
            )

    except Exception as error:

        # Do not reveal internal database errors to the user
        if "UNIQUE" in str(error).upper():
            raise ValueError(
                "This username is already registered."
            ) from error

        raise

    return {
        "username": username,
        "message": "Registration successful."
    }


# ==================================================
# LOCAL 2FA SECRET PROTECTION
# ==================================================

def load_or_create_master_key():
    """
    Load or create a local AES key for protecting TOTP secrets.

    Keep this key file backed up and protected.
    This is local desktop protection, not a replacement
    for Windows DPAPI or a hardware-backed key store.
    """

    APP_MASTER_KEY_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not APP_MASTER_KEY_PATH.exists():

        generated_key = os.urandom(32)

        try:

            with APP_MASTER_KEY_PATH.open("xb") as file:
                file.write(generated_key)

        except FileExistsError:
            # Another process may have created it first
            pass

    master_key = APP_MASTER_KEY_PATH.read_bytes()

    if len(master_key) != 32:
        raise ValueError("Invalid CipherX local master key.")

    return master_key


def protect_totp_secret(username, secret):
    """Encrypt a TOTP secret before storing it in SQLite."""

    master_key = load_or_create_master_key()

    nonce = os.urandom(NONCE_SIZE)

    associated_data = username.lower().encode("utf-8")

    ciphertext = AESGCM(master_key).encrypt(
        nonce,
        secret.encode("ascii"),
        associated_data
    )

    return nonce, ciphertext


def unprotect_totp_secret(user):
    """Decrypt a previously stored TOTP secret."""

    nonce = user["totp_nonce"]
    ciphertext = user["totp_secret_encrypted"]

    if not nonce or not ciphertext:
        raise ValueError("Two-factor setup has not been completed.")

    master_key = load_or_create_master_key()

    associated_data = user["username"].lower().encode("utf-8")

    secret_bytes = AESGCM(master_key).decrypt(
        nonce,
        ciphertext,
        associated_data
    )

    return secret_bytes.decode("ascii")


# ==================================================
# TOTP AUTHENTICATOR
# ==================================================

def generate_totp_secret():
    """Generate a random authenticator secret."""

    return (
        base64.b32encode(secrets.token_bytes(20))
        .decode("ascii")
        .rstrip("=")
    )


def generate_totp_code(secret, for_time=None):
    """Generate a six-digit RFC 6238 TOTP code."""

    secret = secret.strip().upper()

    padding_needed = "=" * ((8 - len(secret) % 8) % 8)

    key = base64.b32decode(
        secret + padding_needed
    )

    timestamp = time.time() if for_time is None else for_time

    counter = int(timestamp // 30)

    message = struct.pack(">Q", counter)

    digest = hmac.new(
        key,
        message,
        hashlib.sha1
    ).digest()

    offset = digest[-1] & 0x0F

    number = (
        struct.unpack(">I", digest[offset:offset + 4])[0]
        & 0x7FFFFFFF
    )

    return str(number % 1000000).zfill(6)


def verify_totp_code(secret, code, for_time=None):
    """Verify a TOTP code with a one-step clock allowance."""

    if not isinstance(code, str) or not re.fullmatch(r"\d{6}", code):
        return False

    timestamp = time.time() if for_time is None else for_time

    for offset in (-30, 0, 30):

        expected = generate_totp_code(
            secret,
            timestamp + offset
        )

        if hmac.compare_digest(expected, code):
            return True

    return False


def get_totp_uri(username, secret):
    """Generate an authenticator-app provisioning URI."""

    label = quote(
        f"CipherX:{username}",
        safe=""
    )

    return (
        f"otpauth://totp/{label}"
        f"?secret={secret}"
        f"&issuer=CipherX"
        f"&algorithm=SHA1"
        f"&digits=6"
        f"&period=30"
    )


# ==================================================
# TWO-FACTOR SETUP
# ==================================================

def begin_totp_setup(username, password):
    """Create a TOTP secret, but do not enable 2FA yet."""

    user = get_user(username)

    if not user:
        raise ValueError("Invalid username or password.")

    verify_password(user, password)

    if user["totp_enabled"]:
        raise ValueError(
            "Two-factor authentication is already enabled. "
            "Disable it before setting up a new authenticator."
        )

    secret = generate_totp_secret()

    nonce, ciphertext = protect_totp_secret(
        user["username"],
        secret
    )

    with get_connection() as connection:

        connection.execute(
            """
            UPDATE users
            SET totp_nonce = ?,
                totp_secret_encrypted = ?,
                totp_enabled = 0
            WHERE username = ? COLLATE NOCASE
            """,
            (nonce, ciphertext, username.strip())
        )

    return {
        "secret": secret,
        "provisioning_uri": get_totp_uri(
            user["username"],
            secret
        ),
        "message": (
            "Add the secret to your authenticator app, "
            "then confirm using its six-digit code."
        )
    }


def confirm_totp_setup(username, password, code):
    """Enable 2FA only after a valid authenticator code."""

    user = get_user(username)

    if not user:
        raise ValueError("Invalid username or password.")

    verify_password(user, password)

    if user["totp_enabled"]:
        raise ValueError("Two-factor authentication is already enabled.")

    secret = unprotect_totp_secret(user)

    if not verify_totp_code(secret, code):
        raise ValueError("Invalid authenticator code.")

    with get_connection() as connection:

        connection.execute(
            """
            UPDATE users
            SET totp_enabled = 1
            WHERE username = ? COLLATE NOCASE
            """,
            (username.strip(),)
        )

    return True


# ==================================================
# LOGIN
# ==================================================

def authenticate(username, password, totp_code=None):
    """Authenticate a user using password and optional TOTP."""

    user = get_user(username)

    if not user:
        raise ValueError("Invalid username or password.")

    verify_password(user, password)

    if user["totp_enabled"]:

        if not totp_code:
            raise ValueError("Authenticator code is required.")

        secret = unprotect_totp_secret(user)

        if not verify_totp_code(secret, totp_code):
            raise ValueError("Invalid authenticator code.")

    return {
        "authenticated": True,
        "username": user["username"],
        "two_factor_enabled": bool(user["totp_enabled"])
    }


# ==================================================
# DISABLE 2FA
# ==================================================

def disable_totp(username, password, code):
    """Disable 2FA after password and authenticator verification."""

    user = get_user(username)

    if not user:
        raise ValueError("Invalid username or password.")

    verify_password(user, password)

    if not user["totp_enabled"]:
        raise ValueError("Two-factor authentication is not enabled.")

    secret = unprotect_totp_secret(user)

    if not verify_totp_code(secret, code):
        raise ValueError("Invalid authenticator code.")

    with get_connection() as connection:

        connection.execute(
            """
            UPDATE users
            SET totp_enabled = 0,
                totp_nonce = NULL,
                totp_secret_encrypted = NULL
            WHERE username = ? COLLATE NOCASE
            """,
            (username.strip(),)
        )

    return True


def account_has_totp(username):
    """Check whether the account has enabled two-factor authentication."""

    user = get_user(username)

    if not user:
        raise ValueError("User account does not exist.")

    return bool(user["totp_enabled"])

def change_password(username, current_password, new_password):
    if not username or not username.strip():
        raise ValueError("Username is required.")

    user = get_user(username)

    if not user:
        raise ValueError("User account was not found.")

    # Verify the current login password
    verify_password(user, current_password)

    # Apply the same password-strength rules as registration
    require_strong_password(new_password, username)

    # Generate a new salt and password hash
    new_salt = os.urandom(SALT_SIZE)
    new_hash = derive_password_key(new_password, new_salt)

    # Update the account password in SQLite
    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE users
            SET password_salt = ?, password_hash = ?
            WHERE username = ? COLLATE NOCASE
            """,
            (new_salt, new_hash, username.strip())
        )

        if cursor.rowcount != 1:
            raise ValueError("Password could not be updated.")