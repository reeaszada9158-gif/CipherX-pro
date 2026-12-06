
def validate_shift(shift):
    if isinstance(shift, bool) or not isinstance(shift, int):
        raise TypeError("Shift must be an integer.")


def encrypt(plain_text, shift):
    if not isinstance(plain_text, str):
        raise TypeError("Plain text must be a string.")

    validate_shift(shift)

    shift %= 26
    result = []

    for char in plain_text:

        if 'A' <= char <= 'Z':
            new_char = chr((ord(char) - ord('A') + shift) % 26 + ord('A'))
            result.append(new_char)

        elif 'a' <= char <= 'z':
            new_char = chr((ord(char) - ord('a') + shift) % 26 + ord('a'))
            result.append(new_char)

        else:
            result.append(char)

    return "".join(result)


def decrypt(cipher_text, shift):
    if not isinstance(cipher_text, str):
        raise TypeError("Cipher text must be a string.")

    return encrypt(cipher_text, -shift)
