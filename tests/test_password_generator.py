import pytest

from security.password_generator import generate_password


def test_generated_password_has_requested_length():
    password = generate_password(24)
    assert len(password) == 24


def test_generated_password_contains_selected_character_groups():
    password = generate_password(
        20,
        use_lowercase=True,
        use_uppercase=True,
        use_digits=True,
        use_symbols=True,
    )
    assert any(char.islower() for char in password)
    assert any(char.isupper() for char in password)
    assert any(char.isdigit() for char in password)
    assert any(not char.isalnum() for char in password)


def test_generator_requires_at_least_one_character_group():
    with pytest.raises(ValueError):
        generate_password(16, False, False, False, False)


def test_generator_rejects_out_of_range_length():
    with pytest.raises(ValueError):
        generate_password(7)
