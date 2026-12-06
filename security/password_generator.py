"""Cryptographically secure password generation for CipherX."""

import secrets
import string


def generate_password(
    length=16,
    use_lowercase=True,
    use_uppercase=True,
    use_digits=True,
    use_symbols=True,
):
    """Generate a random password using the selected character groups.

    The function uses Python's secrets module and does not store the result.
    """
    if isinstance(length, bool) or not isinstance(length, int):
        raise TypeError("Password length must be an integer.")

    if not 8 <= length <= 128:
        raise ValueError("Password length must be between 8 and 128.")

    groups = []

    if use_lowercase:
        groups.append(string.ascii_lowercase)
    if use_uppercase:
        groups.append(string.ascii_uppercase)
    if use_digits:
        groups.append(string.digits)
    if use_symbols:
        groups.append("!@#$%^&*()-_=+[]{}:,.?")

    if not groups:
        raise ValueError("Select at least one character group.")

    if length < len(groups):
        raise ValueError("Password length is too short for selected groups.")

    # Include at least one character from every selected group.
    characters = [secrets.choice(group) for group in groups]
    alphabet = "".join(groups)

    characters.extend(
        secrets.choice(alphabet)
        for _ in range(length - len(characters))
    )

    # Shuffle securely so required characters are not in fixed positions.
    secrets.SystemRandom().shuffle(characters)

    return "".join(characters)
