"""Small text-cleaning helpers used by the project."""

import string


def lowercase_text(text: str) -> str:
    """Return text with all letters converted to lowercase."""
    return text.lower()


def remove_punctuation(text: str) -> str:
    """Replace punctuation marks with spaces, preserving word boundaries."""
    translation = str.maketrans({character: " " for character in string.punctuation})
    return text.translate(translation)


def tokenize_words(text: str) -> list[str]:
    """Split text into words separated by whitespace."""
    return text.split()
