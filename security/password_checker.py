
import re


COMMON_PASSWORDS = {
    "password",
    "password123",
    "12345678",
    "qwerty123",
    "admin123",
    "letmein",
    "welcome123"
}

SEQUENCES = [
    "1234",
    "abcd",
    "qwer",
    "password",
    "0000",
    "1111"
]


def evaluate_password(password, username=None):
    """Evaluate password strength without storing or printing it."""

    if not isinstance(password, str):
        raise TypeError("Password must be a string.")

    if not password:
        raise ValueError("Password cannot be empty.")

    lowered = password.lower()

    checks = {
        "length_12": len(password) >= 12,
        "length_16": len(password) >= 16,
        "lowercase": any(c.islower() for c in password),
        "uppercase": any(c.isupper() for c in password),
        "digit": any(c.isdigit() for c in password),
        "symbol": any(not c.isalnum() for c in password),
        "not_common": lowered not in COMMON_PASSWORDS,
        "no_repeated_pattern": not re.search(
            r"(.)\1{3,}", password
        ),
        "no_common_sequence": not any(
            sequence in lowered for sequence in SEQUENCES
        ),
        "not_username": (
            not username
            or username.lower() not in lowered
        )
    }

    score = sum(checks.values())

    if score >= 8:
        strength = "Strong"
    elif score >= 5:
        strength = "Medium"
    else:
        strength = "Weak"

    suggestions = []

    if len(password) < 12:
        suggestions.append("Use at least 12 characters.")

    if len(password) < 16:
        suggestions.append("Consider using 16 or more characters.")

    if not checks["lowercase"]:
        suggestions.append("Add lowercase letters.")

    if not checks["uppercase"]:
        suggestions.append("Add uppercase letters.")

    if not checks["digit"]:
        suggestions.append("Add numbers.")

    if not checks["symbol"]:
        suggestions.append("Add special characters.")

    if not checks["not_common"]:
        suggestions.append("Avoid common passwords.")

    if not checks["no_repeated_pattern"]:
        suggestions.append("Avoid repeated characters.")

    if not checks["no_common_sequence"]:
        suggestions.append("Avoid predictable sequences.")

    if not checks["not_username"]:
        suggestions.append("Do not include your username.")

    return {
        "score": score,
        "strength": strength,
        "checks": checks,
        "suggestions": suggestions
    }


def require_strong_password(password, username=None):
    """Require a strong password during registration."""

    result = evaluate_password(password, username)

    if result["strength"] != "Strong":
        raise ValueError(
            "Password is not strong enough. "
            + " ".join(result["suggestions"])
        )

    return True
