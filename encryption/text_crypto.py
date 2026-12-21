import base64
import binascii

from encryption.aes_gcm import encrypt_bytes, decrypt_bytes


TEXT_PREFIX = "CIPHERX-TEXT:"
TEXT_MAGIC = b"CXTEXT1"


def encrypt_text(plain_text, password):
    if not isinstance(plain_text, str):
        raise TypeError("Plain text must be a string.")
    if not plain_text:
        raise ValueError("Enter text to encrypt.")

    encrypted = encrypt_bytes(TEXT_MAGIC + plain_text.encode("utf-8"), password)
    encoded = base64.b64encode(encrypted).decode("ascii")
    return TEXT_PREFIX + encoded


def decrypt_text(cipher_text, password):
    if not isinstance(cipher_text, str):
        raise TypeError("Cipher text must be a string.")
    if not cipher_text:
        raise ValueError("Enter text to decrypt.")
    if not cipher_text.startswith(TEXT_PREFIX):
        raise ValueError("This is not valid CipherX text.")

    encoded = cipher_text[len(TEXT_PREFIX):].strip()
    if not encoded:
        raise ValueError("The encrypted text is empty.")

    try:
        encrypted = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as error:
        raise ValueError("The encrypted text is damaged or invalid.") from error

    plaintext = decrypt_bytes(encrypted, password)
    if not plaintext.startswith(TEXT_MAGIC):
        raise ValueError("The encrypted payload is not a CipherX text message.")

    try:
        return plaintext[len(TEXT_MAGIC):].decode("utf-8")
    except UnicodeDecodeError as error:
        raise ValueError("Decrypted text is not valid UTF-8.") from error
