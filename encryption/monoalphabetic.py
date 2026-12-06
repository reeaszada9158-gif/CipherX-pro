
from string import ascii_uppercase

ALPHABET = ascii_uppercase


def validate_key(key):
    if not isinstance(key, str):
        raise TypeError("Key must be a string.")

    key = key.strip().upper()

    if len(key) != 26 or set(key) != set(ALPHABET):
        raise ValueError("Key must contain all 26 letters exactly once.")

    return key


def encrypt(plain_text, key):
    key = validate_key(key)
    mapping = dict(zip(ALPHABET, key))

    result = []

    for char in plain_text:
        if char.upper() in mapping:
            converted = mapping[char.upper()]
            result.append(converted if char.isupper() else converted.lower())
        else:
            result.append(char)

    return "".join(result)


def decrypt(cipher_text, key):
    key = validate_key(key)

    mapping = {
        encrypted: original
        for original, encrypted in zip(ALPHABET, key)
    }

    result = []

    for char in cipher_text:
        if char.upper() in mapping:
            converted = mapping[char.upper()]
            result.append(converted if char.isupper() else converted.lower())
        else:
            result.append(char)

    return "".join(result)
