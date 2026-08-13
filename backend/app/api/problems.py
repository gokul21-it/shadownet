from fastapi import APIRouter, HTTPException, status
from typing import Dict, Any, List, Optional
from app.models.signal import (
    ProblemAnalysisRequest,
    ProblemAnalysisResponse,
    DetectedProblem,
)
from app.services.problem_detection_service import (
    process_candidate_group_into_problem,
    get_detected_problems,
    get_detected_problem_by_id,
    _DETECTED_PROBLEMS_STORE,
)
from app.ml.shadow_config import SHADOW_ALGORITHM_VERSION

router = APIRouter(prefix="/problems", tags=["Detected Problems & Shadow Score Engine"])

@router.get("", response_model=List[DetectedProblem])
def list_detected_problems():
    """
    List all detected emerging problems with Shadow Scores and evidence summaries.
    """
    raw_problems = get_detected_problems()
    return [DetectedProblem(**p) for p in raw_problems]

@router.get("/{problem_id}", response_model=DetectedProblem)
def get_detected_problem(problem_id: str):
    """
    Get detailed detected problem info by ID, including Shadow Score history.
    """
    prob = get_detected_problem_by_id(problem_id)
    if not prob:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Detected Problem '{problem_id}' not found."
        )
    return DetectedProblem(**prob)

@router.post("/analyze", response_model=ProblemAnalysisResponse)
def analyze_candidate_groups(payload: ProblemAnalysisRequest):
    """
    Analyzes candidate groups, computes Shadow Scores, and creates/updates Detected Problems.
    Deduplicates using candidateGroupId — repeated analysis updates existing problems.
    """
    candidate_groups = payload.candidateGroups or []
    signals_map = payload.signalsMap or {}

    if not candidate_groups:
        return ProblemAnalysisResponse(
            success=True,
            groupsAnalyzed=0,
            problemsCreated=0,
            problemsUpdated=0,
            algorithmVersion=SHADOW_ALGORITHM_VERSION,
            detectedProblems=[],
        )

    initial_prob_ids = set(_DETECTED_PROBLEMS_STORE.keys())
    problems_created_count = 0
    problems_updated_count = 0
    processed_problems: List[Dict[str, Any]] = []

    for cg in candidate_groups:
        cg_id = cg.get("id", "")
        # Retrieve associated signals list
        signals = signals_map.get(cg_id, [])

        prob_doc = process_candidate_group_into_problem(cg, signals)
        if prob_doc:
            p_id = prob_doc["id"]
            if p_id in initial_prob_ids:
                problems_updated_count += 1
            else:
                problems_created_count += 1
                initial_prob_ids.add(p_id)

            processed_problems.append(prob_doc)

    return ProblemAnalysisResponse(
        success=True,
        groupsAnalyzed=len(candidate_groups),
        problemsCreated=problems_created_count,
        problemsUpdated=problems_updated_count,
        algorithmVersion=SHADOW_ALGORITHM_VERSION,
        detectedProblems=[DetectedProblem(**p) for p in processed_problems],
    )

@router.post("/analyze/{candidate_group_id}", response_model=Optional[DetectedProblem])
def analyze_single_candidate_group(candidate_group_id: str, payload: Dict[str, Any]):
    """
    Analyzes a single Candidate Group by ID.
    Expects payload containing candidateGroup dict and optional signals list.
    """
    candidate_group = payload.get("candidateGroup") or {"id": candidate_group_id}
    signals = payload.get("signals") or []

    prob_doc = process_candidate_group_into_problem(candidate_group, signals)
    if not prob_doc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Candidate group '{candidate_group_id}' did not meet the minimum Shadow Score evidence threshold (>= 50)."
        )

    return DetectedProblem(**prob_doc)
