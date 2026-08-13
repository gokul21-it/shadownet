# backend/app/models/explanation.py
"""Pydantic models for the Step 7 explanation layer."""
from typing import List, Literal, Optional
from pydantic import BaseModel, Field

class ContributingFactor(BaseModel):
    name: str
    value: float
    strength: str
    explanation: str

class ProblemExplanation(BaseModel):
    problemId: str
    title: str
    summary: str
    problemStatus: Literal["candidate","emerging","warning","critical","resolved"]
    shadowScore: float
    earlyRiskScore: float
    trend: Literal["increasing","stable","decreasing"]
    confidence: Literal["low","medium","high"]
    dataSufficiency: Literal["insufficient","limited","sufficient","strong"]
    evidence: List[str]
    contributingFactors: List[ContributingFactor]
    trendExplanation: str
    riskExplanation: str
    confidenceExplanation: str
    limitations: List[str]
    generatedAt: str = Field(..., description="ISO UTC timestamp")
    algorithmVersion: str = "1.0.0"
    attentionPriority: Literal["normal","watch","high_attention","urgent_review"]
