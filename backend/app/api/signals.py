from fastapi import APIRouter, status, HTTPException
from app.models.signal import (
    SignalCreate,
    SignalProcessingInput,
    ProcessingResponse,
    ProcessedSignal,
)
from app.services.signal_processor import process_signal
from datetime import datetime
import uuid

router = APIRouter(prefix="/signals", tags=["Signals"])

@router.post("", status_code=status.HTTP_201_CREATED)
def submit_signal(payload: SignalCreate):
    """
    Ingest an anonymous weak signal.
    """
    return {
        "id": f"sig-{uuid.uuid4().hex[:8]}",
        "category": payload.category,
        "description": payload.description,
        "location": payload.location,
        "severity": payload.severity or "medium",
        "media": [m.dict() for m in payload.media] if payload.media else None,
        "status": "new",
        "created_at": datetime.utcnow().isoformat() + "Z"
    }

@router.get("")
def list_signals(student_id: str = None):
    """
    List signals submitted (foundation stub).
    """
    return {"items": [], "total": 0}

@router.post("/process", response_model=ProcessingResponse)
def process_signal_endpoint(payload: SignalProcessingInput):
    """
    Process an anonymous student signal through text normalization,
    keyword extraction, and sentiment classification.
    """
    try:
        processed_result: ProcessedSignal = process_signal(payload)
        return ProcessingResponse(
            success=True,
            signalId=processed_result.signalId,
            status="processed",
            processingVersion=processed_result.processingVersion,
            processedSignal=processed_result,
        )
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(ve),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Signal processing error: {str(e)}",
        )
