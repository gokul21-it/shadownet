"""
Sentiment Classification Service for SHADOWNET.
Transparent keyword/phrase-based sentiment classifier returning 'negative', 'neutral', or 'positive'.
"""

from typing import Literal

NEGATIVE_INDICATORS = {
    "broken", "slow", "bad", "problem", "issue", "not working", "unavailable",
    "disconnecting", "dirty", "delay", "difficult", "cannot", "unable",
    "flickering", "noisy", "crowded", "failing", "error", "poor", "terrible",
    "awful", "late", "shortage", "leak", "failure", "queue", "long queue", "long"
}

POSITIVE_INDICATORS = {
    "good", "working", "fixed", "improved", "excellent", "helpful",
    "great", "well", "fast", "resolved", "clean", "smooth", "perfect"
}

def classify_sentiment(text: str) -> Literal["negative", "neutral", "positive"]:
    """
    Classifies the sentiment of the input signal text:
    - Returns 'negative' if negative indicators outweigh positive ones
    - Returns 'positive' if positive indicators outweigh negative ones
    - Returns 'neutral' if indicators are equal or no strong indicators found
    """
    if not text:
        return "neutral"

    lower_text = text.lower()

    # Count occurrences of negative and positive phrases/words
    neg_score = 0
    for indicator in NEGATIVE_INDICATORS:
        if indicator in lower_text:
            neg_score += 1

    pos_score = 0
    for indicator in POSITIVE_INDICATORS:
        # Avoid false positives like "not working" matching "working"
        if indicator == "working" and ("not working" in lower_text or "stop working" in lower_text):
            continue
        if indicator in lower_text:
            pos_score += 1

    if neg_score > pos_score:
        return "negative"
    elif pos_score > neg_score:
        return "positive"
    else:
        return "neutral"
