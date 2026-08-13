"""
Centralized Campus Vocabulary & Phrase Dictionary for SHADOWNET Signal Processing.
"""

from typing import Dict, List, Set

# ─── Multi-Word Phrases ───────────────────────────────────────────────────────
# Priority phrases that convey specific multi-word domain context
CAMPUS_PHRASES: List[str] = [
    "slow internet",
    "network disconnecting",
    "wifi disconnecting",
    "wi-fi disconnecting",
    "computer lab",
    "lab computer",
    "long queue",
    "canteen queue",
    "water shortage",
    "power failure",
    "projector not working",
    "bus delay",
    "broken equipment",
    "ac not working",
    "fan not working",
    "no water",
    "no seats",
    "limited seats",
]

# ─── Category-Specific Domain Terms ───────────────────────────────────────────
CAMPUS_VOCABULARY: Dict[str, Set[str]] = {
    "network": {
        "wifi", "wi-fi", "internet", "network", "connection",
        "disconnect", "disconnecting", "router", "signal", "speed", "slow", "down"
    },
    "classroom": {
        "classroom", "room", "projector", "fan", "light",
        "bench", "desk", "board", "ac", "aircon", "chair", "speaker", "mic"
    },
    "laboratory": {
        "lab", "computer", "system", "pc", "equipment",
        "printer", "hardware", "software", "mouse", "keyboard", "monitor"
    },
    "canteen": {
        "canteen", "food", "queue", "lunch", "breakfast",
        "water", "hygiene", "plate", "table", "price", "quality", "snack"
    },
    "transport": {
        "bus", "transport", "driver", "route", "stop",
        "delay", "late", "timing", "crowded", "van"
    },
    "library": {
        "library", "book", "seat", "reading", "computer",
        "quiet", "noise", "borrow", "journal"
    },
    "infrastructure": {
        "building", "toilet", "washroom", "water", "electricity",
        "power", "maintenance", "elevator", "lift", "staircase", "leak", "door"
    },
    "cleanliness": {
        "clean", "dirty", "garbage", "waste", "smell",
        "dust", "trash", "sanitization", "unhygienic"
    }
}

# ─── Stop Words ───────────────────────────────────────────────────────────────
STOP_WORDS: Set[str] = {
    "a", "an", "the", "and", "or", "but", "if", "because", "as", "what",
    "which", "this", "that", "these", "those", "then", "just", "so", "than",
    "such", "both", "through", "about", "against", "between", "into", "of",
    "during", "before", "after", "above", "below", "to", "from", "up", "down",
    "in", "out", "on", "off", "over", "under", "again", "further", "then",
    "once", "here", "there", "when", "where", "why", "how", "all", "any",
    "both", "each", "few", "more", "most", "other", "some", "such", "no",
    "nor", "not", "only", "own", "same", "so", "than", "too", "very", "can",
    "will", "should", "now", "i", "me", "my", "myself", "we", "our", "ours",
    "you", "your", "yours", "he", "him", "his", "she", "her", "it", "its",
    "they", "them", "their", "is", "am", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "doing"
}
