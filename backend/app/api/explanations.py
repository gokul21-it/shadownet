# backend/app/api/explanations.py
"""Step 7 - Explanation API endpoints.

Routes:
  POST /api/explanations/generate            -> generate all
  POST /api/explanations/generate/{id}       -> generate one
  GET  /api/explanations/{id}                -> retrieve stored explanation
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any

from app.services.explanation_service import (
    generate_explanation_for_all,
    generate_explanation_for_one,
    get_explanation,
)
from app.api.dependencies import require_admin

router = APIRouter(prefix="/explanations", tags=["explanations"])


@router.post("/generate", response_model=Dict[str, Any])
def generate_all(admin=Depends(require_admin)):
    """Generate or refresh explanations for all detected problems."""
    return generate_explanation_for_all()


@router.post("/generate/{problem_id}", response_model=Dict[str, Any])
def generate_one(problem_id: str, admin=Depends(require_admin)):
    """Generate or refresh explanation for a single detected problem."""
    result = generate_explanation_for_one(problem_id)
    if not result.get("success"):
        raise HTTPException(status_code=404, detail=result.get("error", "Not found"))
    return result


@router.get("/{problem_id}", response_model=Dict[str, Any])
def read_explanation(problem_id: str, admin=Depends(require_admin)):
    """Return the stored explanation for a problem."""
    exp = get_explanation(problem_id)
    if exp is None:
        raise HTTPException(
            status_code=404,
            detail=f"No explanation found for problem {problem_id}. Run POST /api/explanations/generate/{problem_id} first."
        )
    return {"problemId": problem_id, "explanation": exp}
