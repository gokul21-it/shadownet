"""
Text and Metadata Normalization Service for SHADOWNET.
"""

import re
from typing import Optional

def normalize_text(text: str) -> str:
    """
    Normalizes input signal description/message:
    - Trims leading/trailing whitespace
    - Replaces repeated spaces/tabs/newlines with a single space
    - Removes unprintable control characters
    - Preserves meaningful punctuation (!, ?, ., -, etc.)
    """
    if not text:
        return ""

    # Remove non-printable control characters (except standard whitespace)
    clean_chars = "".join(ch for ch in text if ch.isprintable() or ch in ("\n", "\r", "\t"))

    # Replace multiple whitespace characters with a single space
    normalized = re.sub(r"\s+", " ", clean_chars).strip()

    return normalized


def normalize_location(location: Optional[str]) -> Optional[str]:
    """
    Normalizes optional location string:
    - Trims whitespace
    - Normalizes repeated spaces
    - Preserves campus room/block naming (e.g. "Computer Lab 2")
    - Avoids collecting personal identifiers or precise GPS/IP coordinates
    """
    if not location:
        return None

    normalized = normalize_text(location)
    return normalized if normalized else None
