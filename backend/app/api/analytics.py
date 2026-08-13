# backend/app/api/analytics.py
"""Step 8 - Analytics API endpoint.

Provides aggregated real-time monitoring and analytics from Firestore.
"""
from fastapi import APIRouter, Depends
from typing import Dict, Any

from app.services.analytics_service import get_analytics_summary
from app.api.dependencies import require_admin

router = APIRouter(prefix="/analytics", tags=["analytics"])

@router.get("/summary", response_model=Dict[str, Any])
def read_analytics_summary(admin=Depends(require_admin)):
    """Return aggregated live analytics summary across all detected problems."""
    return get_analytics_summary()
