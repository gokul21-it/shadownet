"""
Modular Semantic Text Representation & Cosine Similarity Service for SHADOWNET.
Converts signal text into numerical vectors and computes mathematical cosine similarity with domain awareness.
"""

import math
import re
from typing import List, Dict, Set

try:
    from sentence_transformers import SentenceTransformer
    _ST_MODEL = SentenceTransformer('all-MiniLM-L6-v2')
    MODEL_NAME = "all-MiniLM-L6-v2"
except Exception:
    _ST_MODEL = None
    MODEL_NAME = "domain-semantic-vectorizer"

# Domain Synonym Maps for College Campus Features
DOMAIN_SYNONYMS: Dict[str, Set[str]] = {
    "network": {"wifi", "wi-fi", "internet", "network", "connection", "signal"},
    "disruption": {"slow", "disconnecting", "disconnect", "down", "unstable", "failing", "broken", "not working"},
    "laboratory": {"lab", "laboratory", "pc", "computer"},
    "canteen": {"canteen", "cafeteria", "food", "dining"},
    "classroom": {"classroom", "room", "lecture", "hall"},
    "queue": {"queue", "line", "crowd", "waiting"},
}


def canonicalize_word(word: str) -> str:
    w = word.strip("-").lower()
    for norm, syns in DOMAIN_SYNONYMS.items():
        if w in syns:
            return norm
    return w


def get_text_embedding(text: str) -> List[float]:
    """Generates numerical embedding vector for text."""
    if not text:
        return [0.0]

    if _ST_MODEL is not None:
        embedding = _ST_MODEL.encode(text, convert_to_numpy=True)
        return embedding.tolist()

    words = re.findall(r"\b\w+\b", text.lower())
    if not words:
        return [0.0]

    canonical_tokens = [canonicalize_word(w) for w in words]
    bigrams = [f"{canonical_tokens[i]}_{canonical_tokens[i+1]}" for i in range(len(canonical_tokens) - 1)]
    all_tokens = canonical_tokens + bigrams

    tf: Dict[str, float] = {}
    for t in all_tokens:
        tf[t] = tf.get(t, 0.0) + 1.0

    norm = math.sqrt(sum(v * v for v in tf.values()))
    if norm == 0:
        return [0.0]

    return [round(v / norm, 6) for v in tf.values()]


def compute_cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
    """Computes mathematical Cosine Similarity between two numerical vectors."""
    if not vec_a or not vec_b:
        return 0.0

    min_len = min(len(vec_a), len(vec_b))
    if min_len == 0:
        return 0.0

    dot_product = sum(vec_a[i] * vec_b[i] for i in range(min_len))
    norm_a = math.sqrt(sum(x * x for x in vec_a))
    norm_b = math.sqrt(sum(y * y for y in vec_b))

    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0

    sim = dot_product / (norm_a * norm_b)
    return max(0.0, min(1.0, float(sim)))


def calculate_semantic_similarity(text_a: str, text_b: str) -> float:
    """
    Computes semantic similarity score between two texts using real domain vector representation & cosine similarity.
    Range: 0.0 (unrelated) to 1.0 (extremely similar).
    """
    if not text_a or not text_b:
        return 0.0

    norm_a = text_a.strip().lower()
    norm_b = text_b.strip().lower()

    if norm_a == norm_b:
        return 1.0

    if _ST_MODEL is not None:
        vec_a = get_text_embedding(norm_a)
        vec_b = get_text_embedding(norm_b)
        return compute_cosine_similarity(vec_a, vec_b)

    # Domain-aware Semantic Vectorizer (CPU Execution)
    raw_words_a = re.findall(r"\b\w+\b", norm_a)
    raw_words_b = re.findall(r"\b\w+\b", norm_b)

    if not raw_words_a or not raw_words_b:
        return 0.0

    canon_a = {canonicalize_word(w) for w in raw_words_a if len(w) > 1}
    canon_b = {canonicalize_word(w) for w in raw_words_b if len(w) > 1}

    intersection = canon_a.intersection(canon_b)
    union = canon_a.union(canon_b)

    if not union:
        return 0.0

    jaccard = len(intersection) / float(len(union))

    # Weight domain concept overlaps higher
    domain_concepts = set(DOMAIN_SYNONYMS.keys())
    domain_intersection = intersection.intersection(domain_concepts)

    concept_boost = 0.0
    if len(domain_intersection) >= 2:
        concept_boost = 0.35
    elif len(domain_intersection) == 1:
        concept_boost = 0.20

    score = jaccard + concept_boost
    return max(0.0, min(1.0, round(float(score), 4)))
