"""Short code generation utilities."""

import secrets
from typing import Final

ALPHABET: Final[str] = "23456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
KEY_LENGTH: Final[int] = 12


def generate_key(length: int = KEY_LENGTH) -> str:
    """Generate a random Base57 shortcode of the given length."""
    return "".join(secrets.choice(ALPHABET) for _ in range(length))
