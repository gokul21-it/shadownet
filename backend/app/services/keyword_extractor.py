"""
Keyword and Phrase Extraction Service for SHADOWNET.
Extracts campus domain keywords and multi-word phrases from signal text.
"""

import re
from typing import List, Set
from app.services.vocabulary import CAMPUS_PHRASES, CAMPUS_VOCABULARY, STOP_WORDS

def extract_keywords(text: str) -> List[str]:
    """
    Extracts relevant campus keywords and multi-word phrases from input text:
    1. Checks for multi-word phrases (e.g. "slow internet", "computer lab", "long queue")
    2. Tokenizes text into individual words
    3. Matches words against campus domain vocabulary
    4. Filters out stop-words and short tokens
    5. Returns deduplicated list preserving extraction order
    """
    if not text:
        return []

    lower_text = text.lower()
    found_keywords: List[str] = []
    seen: Set[str] = set()

    # 1. Match multi-word phrases
    for phrase in CAMPUS_PHRASES:
        if phrase in lower_text:
            if phrase not in seen:
                seen.add(phrase)
                found_keywords.append(phrase)

    # 2. Extract words matching domain vocabulary or general campus terms
    all_domain_words: Set[str] = set()
    for cat_words in CAMPUS_VOCABULARY.values():
        all_domain_words.update(cat_words)

    # Tokenize words using alphanumeric regex split
    words = re.findall(r"\b[a-zA-Z0-9\-]+\b", lower_text)

    for word in words:
        clean_word = word.strip("-").lower()
        if not clean_word or len(clean_word) < 2:
            continue
        if clean_word in STOP_WORDS:
            continue

        # Canonicalize wifi variations
        if clean_word in ("wi-fi", "wifi"):
            if "wifi" not in seen:
                seen.add("wifi")
                found_keywords.append("wifi")
            continue

        # Check if word is a recognized campus term or meaningful domain word
        if clean_word in all_domain_words:
            if clean_word not in seen:
                seen.add(clean_word)
                found_keywords.append(clean_word)
        elif len(clean_word) >= 4 and clean_word not in STOP_WORDS:
            if clean_word not in seen:
                seen.add(clean_word)
                found_keywords.append(clean_word)

    return found_keywords
