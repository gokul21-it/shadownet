from fastapi import APIRouter, HTTPException, status
from typing import Dict, Any, List
from app.models.signal import (
    SignalPairComparison,
    SimilarityAnalysisRequest,
    SimilarityAnalysisResponse,
    CandidateGroup,
)
from app.ml.similarity import compare_signals
from app.ml.grouping import build_candidate_groups
from app.ml.config import ALGORITHM_VERSION

router = APIRouter(prefix="/similarity", tags=["Similarity & Grouping"])

@router.post("/compare", response_model=SignalPairComparison)
def compare_signal_pair(payload: Dict[str, Any]):
    """
    Compares two processed signals and returns multi-factor similarity breakdown.
    Requires payload containing signalA and signalB dicts.
    """
    signal_a = payload.get("signalA")
    signal_b = payload.get("signalB")

    if not signal_a or not signal_b:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Payload must include both 'signalA' and 'signalB' objects."
        )

    try:
        comparison = compare_signals(signal_a, signal_b)
        return SignalPairComparison(**comparison)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error performing signal pair comparison: {str(e)}"
        )

@router.post("/analyze", response_model=SimilarityAnalysisResponse)
def analyze_and_group_signals(payload: SimilarityAnalysisRequest):
    """
    Runs semantic similarity analysis and candidate signal grouping.
    Groups semantically similar signals into Candidate Signal Groups (status='candidate').
    """
    signals = payload.signals

    if not signals:
        return SimilarityAnalysisResponse(
            success=True,
            groupsCreated=0,
            signalsAnalyzed=0,
            algorithmVersion=ALGORITHM_VERSION,
            candidateGroups=[],
        )

    try:
        raw_groups = build_candidate_groups(signals)
        candidate_groups = [CandidateGroup(**g) for g in raw_groups]

        return SimilarityAnalysisResponse(
            success=True,
            groupsCreated=len(candidate_groups),
            signalsAnalyzed=len(signals),
            algorithmVersion=ALGORITHM_VERSION,
            candidateGroups=candidate_groups,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error executing similarity grouping analysis: {str(e)}"
        )
