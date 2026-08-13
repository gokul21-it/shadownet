"""
Signal Processor Orchestration Service for SHADOWNET.
Orchestrates text normalization, keyword extraction, sentiment classification, and metadata normalization.
"""

from datetime import datetime, timezone
from app.models.signal import SignalProcessingInput, ProcessedSignal
from app.services.text_processing import normalize_text, normalize_location
from app.services.keyword_extractor import extract_keywords
from app.services.sentiment import classify_sentiment

PROCESSING_VERSION = "1.0.0"

def process_signal(signal_input: SignalProcessingInput) -> ProcessedSignal:
    """
    Orchestrates signal processing:
    1. Normalizes message text
    2. Normalizes location string
    3. Extracts campus keywords & multi-word phrases
    4. Classifies sentiment (negative / neutral / positive)
    5. Returns ProcessedSignal model ready for Firestore update
    """
    # 1. Normalize text
    normalized_text = normalize_text(signal_input.message)

    # 2. Normalize location
    normalized_location = normalize_location(signal_input.location)

    # 3. Extract keywords & phrases
    keywords = extract_keywords(normalized_text)

    # 4. Classify sentiment
    sentiment = classify_sentiment(normalized_text)

    # 5. Build ProcessedSignal
    processed_signal = ProcessedSignal(
        signalId=signal_input.signalId,
        normalizedText=normalized_text,
        category=signal_input.category,
        location=normalized_location,
        severity=signal_input.severity,
        sentiment=sentiment,
        keywords=keywords,
        processedAt=datetime.now(timezone.utc).isoformat(),
        processingVersion=PROCESSING_VERSION,
    )

    return processed_signal
