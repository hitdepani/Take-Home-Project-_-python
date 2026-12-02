"""Utility functions for cleaning text, counting words, and extracting emails."""

import re
import string

EMAIL_PATTERN = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"


def extract_emails(text: str) -> list[str]:
    """Return unique email IDs found in text while preserving order."""
    matches = re.findall(EMAIL_PATTERN, text)
    return list(dict.fromkeys(matches))


def clean_single_word(word: str) -> str:
    """Normalize a single word by removing surrounding punctuation and lowercasing."""
    return word.strip(string.punctuation).lower()


def extract_clean_words(text: str) -> list[str]:
    """Remove email IDs, strip punctuation around words, and lowercase all words."""
    text_without_emails = re.sub(EMAIL_PATTERN, " ", text)
    cleaned_words: list[str] = []
    for token in text_without_emails.split():
        cleaned = clean_single_word(token)
        if cleaned:
            cleaned_words.append(cleaned)
    return cleaned_words


def count_statistics(text: str) -> dict[str, int]:
    """Count total lines, cleaned words, and characters (including spaces and newlines)."""
    lines = len(text.splitlines())
    words = len(extract_clean_words(text))
    characters = len(text)
    return {
        "lines": lines,
        "words": words,
        "characters": characters,
    }


def get_unique_words(words: list[str]) -> list[str]:
    """Return all unique words sorted alphabetically."""
    return sorted(set(words))


def count_word_frequency(words: list[str]) -> dict[str, int]:
    """Return a dictionary mapping each word to its occurrence count."""
    freq: dict[str, int] = {}
    for word in words:
        freq[word] = freq.get(word, 0) + 1
    return dict(sorted(freq.items()))


def get_top_words(freq: dict[str, int], top_n: int = 5) -> list[tuple[str, int]]:
    """Return the top_n most frequent words, breaking ties alphabetically."""
    sorted_items = sorted(freq.items(), key=lambda item: (-item[1], item[0]))
    return sorted_items[:top_n]