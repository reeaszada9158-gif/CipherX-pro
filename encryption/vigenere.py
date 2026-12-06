
def validate_key(key):
    if not isinstance(key, str):
        raise TypeError("Key must be a string.")

    key = key.strip().upper()

    if not key or not all('A' <= char <= 'Z' for char in key):
        raise ValueError("Key must contain English letters only.")

    return key


def transform(text, key, direction):
    if not isinstance(text, str):
        raise TypeError("Text must be a string.")

    key = validate_key(key)

    result = []
    key_index = 0

    for char in text:

        if 'A' <= char <= 'Z':
            base = ord('A')
            shift = ord(key[key_index % len(key)]) - base

            new_char = chr(
                (ord(char) - base + direction * shift) % 26 + base
            )

            result.append(new_char)
            key_index += 1

        elif 'a' <= char <= 'z':
            base = ord('a')
            shift = ord(key[key_index % len(key)]) - ord('A')

            new_char = chr(
                (ord(char) - base + direction * shift) % 26 + base
            )

            result.append(new_char)
            key_index += 1

        else:
            result.append(char)

    return "".join(result)


def encrypt(plain_text, key):
    return transform(plain_text, key, 1)


def decrypt(cipher_text, key):
    return transform(cipher_text, key, -1)
