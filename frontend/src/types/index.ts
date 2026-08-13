// ─── Media Attachment ────────────────────────────────────────────────────────

export interface MediaAttachment {
  id: string;
  type: 'image' | 'video';
  url: string;
  publicId?: string;
  resourceType?: 'image' | 'video';
  uploadedAt: string;
}

// ─── Signal Types ────────────────────────────────────────────────────────────

export type SignalCategory =
  | 'wifi' | 'wifi_network' | 'classroom' | 'laboratory'
  | 'canteen' | 'transport' | 'library' | 'infrastructure'
  | 'academic' | 'other';

export type SignalSeverity = 'low' | 'medium' | 'high';
export type SignalStatus = 'new' | 'processed' | 'pending' | 'reviewed' | 'escalated' | 'resolved';

export interface Signal {
  id: string;
  category: SignalCategory;
  description: string;
  location?: string;
  severity?: SignalSeverity;
  status: SignalStatus;
  createdAt: string;
  studentId?: string;
  media?: MediaAttachment[];
  normalizedText?: string;
  sentiment?: 'negative' | 'neutral' | 'positive';
  keywords?: string[];
  processedAt?: string;
  processingVersion?: string;
}

export interface ProcessedSignal {
  signalId: string;
  normalizedText: string;
  category: SignalCategory;
  location?: string;
  severity: SignalSeverity;
  sentiment: 'negative' | 'neutral' | 'positive';
  keywords: string[];
  processedAt: string;
  processingVersion: string;
}

export interface ProcessingResponse {
  success: boolean;
  signalId: string;
  status: string;
  processingVersion: string;
  processedSignal: ProcessedSignal;
}

// ─── Step 4 Candidate Group & Similarity Types ────────────────────────────────

export interface SignalPairComparison {
  signalAId: string;
  signalBId: string;
  semanticSimilarity: number;
  categoryScore: number;
  locationScore: number;
  temporalScore: number;
  combinedScore: number;
  compatible: boolean;
  reasons: string[];
}

export interface CandidateGroup {
  id: string;
  signalIds: string[];
  category: string;
  representativeLocation?: string;
  averageSimilarity: number;
  signalCount: number;
  status: 'candidate';
  firstSignalAt: string;
  lastSignalAt: string;
  reasons: string[];
  algorithmVersion: string;
  createdAt: string;
  updatedAt: string;
}

export interface SimilarityAnalysisResponse {
  success: boolean;
  groupsCreated: number;
  signalsAnalyzed: number;
  algorithmVersion: string;
  candidateGroups: CandidateGroup[];
}

// ─── Step 5 Shadow Score & Detected Problem Types ─────────────────────────────

export interface ScoreHistoryEntry {
  score: number;
  status: string;
  trend: string;
  signalCount: number;
  calculatedAt: string;
  algorithmVersion: string;
}

export interface MetricScore {
  score: number;
  count?: number;
}

export interface EvidenceSummary {
  signalVolume: MetricScore;
  semanticConsistency: MetricScore;
  locationConsistency: MetricScore;
  recurrence: MetricScore;
  trend: MetricScore;
  diversity: MetricScore;
}

export type ProblemStatus = 'candidate' | 'emerging' | 'warning' | 'critical' | 'resolved';
export type ProblemSeverity = 'low' | 'medium' | 'high' | 'critical';
export type TrendDirection = 'increasing' | 'stable' | 'decreasing';
export type ConfidenceLevel = 'low' | 'medium' | 'high';

// ─── Step 6 Early Risk Types ──────────────────────────────────────────────────

export interface EarlyRiskSummary {
  score: number;
  level: 'low' | 'medium' | 'high' | 'critical' | 'insufficient_data';
  dataSufficiency?: string;
  confidence?: string;
  trendStability?: string;
  calculatedAt?: string;
}

// ─── Step 7 Explanation Types ─────────────────────────────────────────────────

export interface ContributingFactor {
  name: string;
  value: number;
  strength: string;
  explanation: string;
}

export type AttentionPriority = 'normal' | 'watch' | 'high_attention' | 'urgent_review';

export interface ProblemExplanation {
  problemId: string;
  title: string;
  summary: string;
  problemStatus: ProblemStatus;
  shadowScore: number;
  earlyRiskScore: number;
  trend: TrendDirection;
  confidence: ConfidenceLevel;
  dataSufficiency: 'insufficient' | 'limited' | 'sufficient' | 'strong';
  evidence: string[];
  contributingFactors: ContributingFactor[];
  trendExplanation: string;
  riskExplanation: string;
  confidenceExplanation: string;
  limitations: string[];
  generatedAt: string;
  algorithmVersion: string;
  attentionPriority: AttentionPriority;
}

export interface DetectedProblem {
  id: string;
  candidateGroupId: string;
  title: string;
  description: string;
  category: string;
  location?: string;
  signalCount: number;
  firstSignalAt: string;
  lastSignalAt: string;
  shadowScore: number;
  confidence: ConfidenceLevel;
  severity: ProblemSeverity;
  trend: TrendDirection;
  status: ProblemStatus;
  evidence: EvidenceSummary;
  reasons: string[];
  scoreHistory?: ScoreHistoryEntry[];
  algorithmVersion: string;
  createdAt: string;
  updatedAt: string;
  earlyRisk?: EarlyRiskSummary;
  explanation?: ProblemExplanation;
}

export interface ProblemAnalysisResponse {
  success: boolean;
  groupsAnalyzed: number;
  problemsCreated: number;
  problemsUpdated: number;
  algorithmVersion: string;
  detectedProblems: DetectedProblem[];
}

// ─── User / Auth Types ───────────────────────────────────────────────────────

export interface StudentUser {
  uid: string;
  displayName?: string;
  email?: string;
  isAnonymous: boolean;
}

export interface AdminUser {
  uid: string;
  email: string;
  displayName: string;
  role: 'admin' | 'superadmin';
}

// ─── API Response Types ──────────────────────────────────────────────────────

export interface HealthResponse {
  status: 'ok' | 'error';
  service: string;
}

export interface ApiError {
  detail: string;
  status_code: number;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
}
