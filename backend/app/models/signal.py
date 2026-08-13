from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Literal, Dict, Any

SignalCategory = Literal[
    'wifi',
    'wifi_network',
    'classroom',
    'laboratory',
    'canteen',
    'transport',
    'library',
    'infrastructure',
    'academic',
    'other'
]

SignalSeverity = Literal['low', 'medium', 'high']

class MediaAttachment(BaseModel):
    id: str
    type: Literal['image', 'video']
    url: str
    publicId: Optional[str] = None
    resourceType: Optional[Literal['image', 'video']] = None
    uploadedAt: Optional[str] = None

class SignalCreate(BaseModel):
    category: SignalCategory
    description: str = Field(..., min_length=1, description="Observation or weak signal description")
    location: Optional[str] = Field(None, description="Optional campus location indicator")
    severity: Optional[SignalSeverity] = "medium"
    media: Optional[List[MediaAttachment]] = Field(None, description="Optional evidence media uploaded to Cloudinary")

class SignalProcessingInput(BaseModel):
    signalId: str = Field(..., alias="id", description="Unique signal identifier")
    message: str = Field(..., alias="description", description="Signal message or description")
    category: SignalCategory
    location: Optional[str] = None
    severity: SignalSeverity = "medium"
    timestamp: Optional[str] = Field(None, alias="createdAt", description="ISO timestamp")
    media: Optional[List[MediaAttachment]] = None

    @field_validator('message', mode='before')
    def validate_message(cls, v):
        if not v or not str(v).strip():
            raise ValueError("Message / description cannot be empty.")
        return str(v)

    class Config:
        populate_by_name = True

class ProcessedSignal(BaseModel):
    signalId: str
    normalizedText: str
    category: str
    location: Optional[str] = None
    severity: SignalSeverity
    sentiment: Literal['negative', 'neutral', 'positive']
    keywords: List[str]
    processedAt: str
    processingVersion: str = "1.0.0"

class ProcessingResponse(BaseModel):
    success: bool = True
    signalId: str
    status: str = "processed"
    processingVersion: str = "1.0.0"
    processedSignal: ProcessedSignal

class SignalPairComparison(BaseModel):
    signalAId: str
    signalBId: str
    semanticSimilarity: float
    categoryScore: float
    locationScore: float
    temporalScore: float
    combinedScore: float
    compatible: bool
    reasons: List[str]

class CandidateGroup(BaseModel):
    id: str
    signalIds: List[str]
    category: str
    representativeLocation: Optional[str] = None
    averageSimilarity: float
    signalCount: int
    status: Literal['candidate'] = "candidate"
    firstSignalAt: str
    lastSignalAt: str
    reasons: List[str]
    algorithmVersion: str = "1.0.0"
    createdAt: str
    updatedAt: str

class SimilarityAnalysisRequest(BaseModel):
    signals: List[Dict[str, Any]]

class SimilarityAnalysisResponse(BaseModel):
    success: bool = True
    groupsCreated: int
    signalsAnalyzed: int
    algorithmVersion: str = "1.0.0"
    candidateGroups: List[CandidateGroup]

# ─── Step 5 Shadow Score & Detected Problem Schemas ───────────────────────────

class ScoreHistoryEntry(BaseModel):
    score: float
    status: str
    trend: str
    signalCount: int
    calculatedAt: str
    algorithmVersion: str = "1.0.0"

class MetricScore(BaseModel):
    score: float
    count: Optional[int] = None

class EvidenceSummary(BaseModel):
    signalVolume: MetricScore
    semanticConsistency: MetricScore
    locationConsistency: MetricScore
    recurrence: MetricScore
    trend: MetricScore
    diversity: MetricScore

class DetectedProblem(BaseModel):
    id: str
    candidateGroupId: str
    title: str
    description: str
    category: str
    location: Optional[str] = None
    signalCount: int
    firstSignalAt: str
    lastSignalAt: str
    shadowScore: float
    confidence: Literal['low', 'medium', 'high']
    severity: Literal['low', 'medium', 'high', 'critical']
    trend: Literal['increasing', 'stable', 'decreasing']
    status: Literal['candidate', 'emerging', 'warning', 'critical', 'resolved']
    evidence: EvidenceSummary
    reasons: List[str] = []
    scoreHistory: Optional[List[ScoreHistoryEntry]] = None
    algorithmVersion: str = "1.0.0"
    createdAt: str
    updatedAt: str

class ProblemAnalysisRequest(BaseModel):
    candidateGroups: Optional[List[Dict[str, Any]]] = None
    signalsMap: Optional[Dict[str, List[Dict[str, Any]]]] = None

class ProblemAnalysisResponse(BaseModel):
    success: bool = True
    groupsAnalyzed: int
    problemsCreated: int
    problemsUpdated: int
    algorithmVersion: str = "1.0.0"
    detectedProblems: List[DetectedProblem]

class SignalResponse(BaseModel):
    id: str
    category: SignalCategory
    description: str
    location: Optional[str] = None
    media: Optional[List[MediaAttachment]] = None
    status: str = "pending"
    created_at: str

class ProblemResponse(BaseModel):
    id: str
    title: str
    category: SignalCategory
    severity: Literal['low', 'medium', 'high', 'critical']
    signal_count: int
    first_detected_at: str
    last_updated_at: str
    status: Literal['open', 'investigating', 'resolved']
    description: str
