import React, { useState, useEffect } from "react";
import {
  Box, Typography, Grid, Card, CardContent, Chip, Stack,
  Alert, Paper, Button, LinearProgress, Divider,
  Accordion, AccordionSummary, AccordionDetails,
  CircularProgress,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import CheckCircleOutlineIcon from "@mui/icons-material/CheckCircleOutlined";
import WarningAmberIcon from "@mui/icons-material/WarningAmber";
import TrendingUpIcon from "@mui/icons-material/TrendingUp";
import TrendingFlatIcon from "@mui/icons-material/TrendingFlat";
import TrendingDownIcon from "@mui/icons-material/TrendingDown";
import InfoOutlinedIcon from "@mui/icons-material/InfoOutlined";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";
import AutoAwesomeIcon from "@mui/icons-material/AutoAwesome";
import BlockIcon from "@mui/icons-material/Block";
import {
  ResponsiveContainer, LineChart, Line, XAxis, YAxis,
  CartesianGrid, Tooltip as RechartsTooltip, ReferenceLine,
} from "recharts";
import { useNavigate, useParams } from "react-router-dom";
import type { DetectedProblem, TrendDirection, ProblemStatus, ProblemExplanation, AttentionPriority } from "../../types";

const STATUS_COLOR: Record<ProblemStatus, string> = {
  candidate: "#757575", emerging: "#0288d1", warning: "#ed6c02",
  critical: "#d32f2f", resolved: "#2e7d32",
};

const PRIORITY_CONFIG: Record<AttentionPriority, { bg: string; text: string; label: string }> = {
  normal:         { bg: "#e0e0e0", text: "#424242", label: "NORMAL" },
  watch:          { bg: "#fff3e0", text: "#e65100", label: "WATCH" },
  high_attention: { bg: "#fff8e1", text: "#f57f17", label: "HIGH ATTENTION" },
  urgent_review:  { bg: "#ffebee", text: "#c62828", label: "URGENT REVIEW" },
};

const TrendIcon = ({ trend }: { trend: TrendDirection }) => {
  if (trend === "increasing") return <TrendingUpIcon sx={{ color: "#d32f2f" }} />;
  if (trend === "decreasing") return <TrendingDownIcon sx={{ color: "#2e7d32" }} />;
  return <TrendingFlatIcon sx={{ color: "#757575" }} />;
};

const EvidenceBar: React.FC<{ label: string; score: number; weight: number; count?: number }> = ({ label, score, weight, count }) => (
  <Box sx={{ mb: 2 }}>
    <Stack direction="row" sx={{ justifyContent: "space-between", mb: 0.5 }}>
      <Typography variant="caption" sx={{ fontWeight: 600, color: "text.secondary" }}>
        {label}
        <Typography component="span" variant="caption" sx={{ color: "text.disabled", ml: 0.5 }}>(Weight: {(weight * 100).toFixed(0)}%)</Typography>
      </Typography>
      <Typography variant="caption" sx={{ fontWeight: 700 }}>
        {(score * 100).toFixed(1)}%
        {count !== undefined && <span style={{ color: "#999", marginLeft: 4 }}>({count} signals)</span>}
      </Typography>
    </Stack>
    <LinearProgress variant="determinate" value={score * 100} sx={{ height: 6, borderRadius: 3, bgcolor: "grey.100", "& .MuiLinearProgress-bar": { bgcolor: score >= 0.75 ? "#2e7d32" : score >= 0.50 ? "#ed6c02" : "#757575", borderRadius: 3 } }} />
  </Box>
);

const WHAT_CANNOT: string[] = [
  "It cannot verify the physical cause automatically.",
  "It cannot identify individual reporters.",
  "It cannot guarantee that every signal describes the same real-world event.",
  "It cannot guarantee that an issue will worsen.",
  "It cannot determine intent behind submissions.",
];

interface ExplanationSectionProps {
  problemId: string;
  explanation?: ProblemExplanation;
  onGenerate: () => void;
  generating: boolean;
}

const ExplanationSection: React.FC<ExplanationSectionProps> = ({ problemId, explanation, onGenerate, generating }) => {
  if (!explanation && !generating) {
    return (
      <Card sx={{ border: "2px dashed", borderColor: "primary.light", borderRadius: 3 }}>
        <CardContent sx={{ p: 3, textAlign: "center" }}>
          <AutoAwesomeIcon sx={{ fontSize: 40, color: "primary.main", mb: 1 }} />
          <Typography variant="h6" sx={{ fontWeight: 700, mb: 1 }}>AI Explainability Available</Typography>
          <Typography variant="body2" sx={{ color: "text.secondary", mb: 2 }}>
            Generate a human-readable explanation of why SHADOWNET flagged this problem, based entirely on real stored evidence.
          </Typography>
          <Button id={`generate-explanation-${problemId}`} variant="contained" startIcon={<AutoAwesomeIcon />} onClick={onGenerate}>
            Generate Explanation
          </Button>
        </CardContent>
      </Card>
    );
  }
  if (generating) {
    return (
      <Card sx={{ borderRadius: 3 }}>
        <CardContent sx={{ p: 3, textAlign: "center" }}>
          <CircularProgress size={32} sx={{ mb: 1 }} />
          <Typography variant="body2" sx={{ color: "text.secondary" }}>Generating explanation from stored evidence…</Typography>
        </CardContent>
      </Card>
    );
  }
  if (!explanation) return null;

  const priority = PRIORITY_CONFIG[explanation.attentionPriority] ?? PRIORITY_CONFIG.normal;

  return (
    <Stack spacing={3}>
      <Card sx={{ bgcolor: "#0a0f1e", color: "white", borderRadius: 3 }}>
        <CardContent sx={{ p: 3 }}>
          <Stack direction="row" spacing={1} sx={{ alignItems: "center", mb: 1.5 }}>
            <AutoAwesomeIcon sx={{ color: "#7c5cfc" }} />
            <Typography variant="overline" sx={{ color: "#7c5cfc", fontWeight: 700, letterSpacing: "0.1em" }}>WHY SHADOWNET FLAGGED THIS</Typography>
          </Stack>
          <Typography variant="h5" sx={{ fontWeight: 800, mb: 0.5 }}>{explanation.title}</Typography>
          <Typography variant="body2" sx={{ color: "rgba(255,255,255,0.7)", mb: 2 }}>{explanation.summary}</Typography>
          <Stack direction="row" sx={{ flexWrap: "wrap", gap: 2 }}>
            {[
              { label: "SHADOW SCORE", value: explanation.shadowScore.toFixed(1), sub: "/100", color: "#7c5cfc" },
              { label: "EARLY RISK",   value: explanation.earlyRiskScore.toFixed(1), sub: "/100", color: explanation.earlyRiskScore >= 75 ? "#ef5350" : explanation.earlyRiskScore >= 50 ? "#ffa726" : "#66bb6a" },
            ].map(({ label, value, sub, color }) => (
              <Box key={label} sx={{ textAlign: "center" }}>
                <Typography variant="caption" sx={{ color: "rgba(255,255,255,0.5)", display: "block" }}>{label}</Typography>
                <Typography variant="h4" sx={{ fontWeight: 900, color }}>{value}</Typography>
                <Typography variant="caption" sx={{ color: "rgba(255,255,255,0.4)" }}>{sub}</Typography>
              </Box>
            ))}
            <Box sx={{ textAlign: "center" }}>
              <Typography variant="caption" sx={{ color: "rgba(255,255,255,0.5)", display: "block" }}>TREND</Typography>
              <Stack direction="row" spacing={0.5} sx={{ alignItems: "center", mt: 0.5 }}>
                <TrendIcon trend={explanation.trend} />
                <Typography variant="body1" sx={{ fontWeight: 700, textTransform: "capitalize" }}>{explanation.trend}</Typography>
              </Stack>
            </Box>
            <Box sx={{ textAlign: "center" }}>
              <Typography variant="caption" sx={{ color: "rgba(255,255,255,0.5)", display: "block" }}>CONFIDENCE</Typography>
              <Typography variant="body1" sx={{ fontWeight: 700, textTransform: "uppercase", mt: 0.5 }}>{explanation.confidence}</Typography>
            </Box>
            <Box sx={{ textAlign: "center" }}>
              <Typography variant="caption" sx={{ color: "rgba(255,255,255,0.5)", display: "block" }}>DATA</Typography>
              <Typography variant="body1" sx={{ fontWeight: 700, textTransform: "uppercase", mt: 0.5 }}>{explanation.dataSufficiency}</Typography>
            </Box>
          </Stack>
          <Box sx={{ mt: 2 }}>
            <Chip icon={<WarningAmberIcon />} label={`ADMIN ATTENTION: ${priority.label}`} sx={{ bgcolor: priority.bg, color: priority.text, fontWeight: 700, fontSize: "0.75rem" }} />
          </Box>
        </CardContent>
      </Card>

      <Card sx={{ borderRadius: 3 }}>
        <CardContent sx={{ p: 3 }}>
          <Typography variant="h6" sx={{ fontWeight: 700, mb: 2 }}>? Key Evidence</Typography>
          <Stack spacing={1}>
            {explanation.evidence.map((item, i) => (
              <Stack key={i} direction="row" spacing={1} sx={{ alignItems: "flex-start" }}>
                <CheckCircleOutlineIcon sx={{ fontSize: 16, color: "success.main", mt: 0.3, flexShrink: 0 }} />
                <Typography variant="body2">{item}</Typography>
              </Stack>
            ))}
          </Stack>
        </CardContent>
      </Card>

      <Card sx={{ borderRadius: 3, bgcolor: "#f8f4ff" }}>
        <CardContent sx={{ p: 3 }}>
          <Typography variant="h6" sx={{ fontWeight: 700, mb: 1.5 }}>WHY THIS MATTERS</Typography>
          <Typography variant="body2" sx={{ fontStyle: "italic", color: "text.secondary", mb: 2 }}>
            "{explanation.trendExplanation} {explanation.riskExplanation}"
          </Typography>
          <Divider sx={{ my: 1.5 }} />
          <Typography variant="caption" sx={{ color: "text.secondary", display: "block", mb: 0.5 }}>Confidence</Typography>
          <Typography variant="body2">{explanation.confidenceExplanation}</Typography>
        </CardContent>
      </Card>

      {explanation.contributingFactors.length > 0 && (
        <Card sx={{ borderRadius: 3 }}>
          <CardContent sx={{ p: 3 }}>
            <Typography variant="h6" sx={{ fontWeight: 700, mb: 2 }}>Contributing Factors</Typography>
            <Stack spacing={1.5}>
              {explanation.contributingFactors.map((f) => (
                <Box key={f.name}>
                  <Stack direction="row" sx={{ justifyContent: "space-between", mb: 0.5 }}>
                    <Typography variant="caption" sx={{ fontWeight: 700 }}>{f.name}</Typography>
                    <Stack direction="row" spacing={1} sx={{ alignItems: "center" }}>
                      <Chip label={f.strength} size="small" variant="outlined" sx={{ fontSize: "0.65rem", height: 20 }} />
                      <Typography variant="caption" sx={{ fontWeight: 700 }}>{(f.value * 100).toFixed(1)}%</Typography>
                    </Stack>
                  </Stack>
                  <LinearProgress variant="determinate" value={f.value * 100} sx={{ height: 5, borderRadius: 3, bgcolor: "grey.100", "& .MuiLinearProgress-bar": { bgcolor: f.value >= 0.75 ? "#7c5cfc" : f.value >= 0.50 ? "#0288d1" : "#9e9e9e", borderRadius: 3 } }} />
                  <Typography variant="caption" sx={{ color: "text.disabled" }}>{f.explanation}</Typography>
                </Box>
              ))}
            </Stack>
          </CardContent>
        </Card>
      )}

      <Card sx={{ borderRadius: 3, border: "1px solid", borderColor: priority.text + "40", bgcolor: priority.bg + "80" }}>
        <CardContent sx={{ p: 3 }}>
          <Typography variant="h6" sx={{ fontWeight: 700, mb: 1, color: priority.text }}>ADMIN ATTENTION: {priority.label}</Typography>
          <Typography variant="body2" sx={{ color: "text.secondary", mb: 1 }}>
            Suggested next step: <strong>Review and verify the reported conditions associated with this detected problem.</strong>
          </Typography>
          <Typography variant="caption" sx={{ color: "text.disabled" }}>
            This is an admin attention label — not an automated action or disciplinary instruction.
          </Typography>
        </CardContent>
      </Card>

      <Accordion sx={{ borderRadius: "12px !important", "&:before": { display: "none" } }}>
        <AccordionSummary expandIcon={<ExpandMoreIcon />}>
          <Stack direction="row" spacing={1} sx={{ alignItems: "center" }}>
            <BlockIcon sx={{ color: "text.secondary", fontSize: 18 }} />
            <Typography variant="subtitle2" sx={{ fontWeight: 700 }}>What SHADOWNET Cannot Determine</Typography>
          </Stack>
        </AccordionSummary>
        <AccordionDetails>
          <Stack spacing={0.8}>
            {[...WHAT_CANNOT, ...explanation.limitations.filter(l => !WHAT_CANNOT.includes(l))].map((l, i) => (
              <Stack key={i} direction="row" spacing={1} sx={{ alignItems: "flex-start" }}>
                <Typography variant="body2" sx={{ color: "text.disabled", flexShrink: 0 }}>•</Typography>
                <Typography variant="body2" sx={{ color: "text.secondary" }}>{l}</Typography>
              </Stack>
            ))}
          </Stack>
        </AccordionDetails>
      </Accordion>

      <Alert severity="info" icon={<InfoOutlinedIcon />} sx={{ borderRadius: 2 }}>
        <strong>DISCLAIMER: </strong>SHADOWNET provides evidence-based early warnings. Scores are <strong>not probabilities or guaranteed predictions</strong>.
        All values are derived from real, aggregated, anonymous signal data. Generated: {new Date(explanation.generatedAt).toLocaleString()} · v{explanation.algorithmVersion}
      </Alert>

      <Box sx={{ textAlign: "right" }}>
        <Button id={`regenerate-explanation-${explanation.problemId}`} size="small" variant="outlined" onClick={onGenerate} disabled={generating} startIcon={<AutoAwesomeIcon />}>
          Regenerate Explanation
        </Button>
      </Box>
    </Stack>
  );
};

const ADMIN_TOKEN = (import.meta as { env: Record<string, string> }).env.VITE_ADMIN_TOKEN ?? "shadownet-admin-secret";
const API_URL    = (import.meta as { env: Record<string, string> }).env.VITE_API_URL    ?? "http://127.0.0.1:8000";

const ProblemDetail: React.FC = () => {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const [problem,     setProblem]     = useState<DetectedProblem | null>(null);
  const [loading,     setLoading]     = useState(true);
  const [explanation, setExplanation] = useState<ProblemExplanation | undefined>(undefined);
  const [generating,  setGenerating]  = useState(false);

  useEffect(() => {
    if (!id) return;
    (async () => {
      try {
        const res = await fetch(`${API_URL}/api/problems/${id}`, { headers: { "X-Admin-Token": ADMIN_TOKEN } });
        if (!res.ok) throw new Error("Not found");
        const data: DetectedProblem = await res.json();
        setProblem(data);
        if (data.explanation) { setExplanation(data.explanation); return; }
        const expRes = await fetch(`${API_URL}/api/explanations/${id}`, { headers: { "X-Admin-Token": ADMIN_TOKEN } });
        if (expRes.ok) { const expData = await expRes.json(); if (expData.explanation) setExplanation(expData.explanation); }
      } catch { /* not found */ } finally { setLoading(false); }
    })();
  }, [id]);

  const handleGenerateExplanation = async () => {
    if (!id) return;
    setGenerating(true);
    try {
      const res = await fetch(`${API_URL}/api/explanations/generate/${id}`, { method: "POST", headers: { "X-Admin-Token": ADMIN_TOKEN } });
      if (!res.ok) throw new Error("Generation failed");
      const data = await res.json();
      if (data.explanation) setExplanation(data.explanation);
    } catch (err) { console.error(err); } finally { setGenerating(false); }
  };

  if (loading) return <Box sx={{ display: "flex", justifyContent: "center", mt: 10 }}><CircularProgress /></Box>;
  if (!problem) {
    return (
      <Box>
        <Button startIcon={<ArrowBackIcon />} onClick={() => navigate("/admin/problems")} sx={{ mb: 3 }}>Back to Detected Problems</Button>
        <Paper variant="outlined" sx={{ p: 6, textAlign: "center", borderRadius: 3 }}>
          <Typography variant="h6" sx={{ fontWeight: 600, mb: 1 }}>Problem Not Found</Typography>
          <Typography variant="body2" sx={{ color: "text.secondary" }}>Problem ID <strong>{id}</strong> could not be found or has not yet been analysed.</Typography>
        </Paper>
      </Box>
    );
  }

  const scoreHistory = problem.scoreHistory || [];
  const chartData = scoreHistory.map((h, i) => ({ name: `Run ${i + 1}`, score: h.score, date: new Date(h.calculatedAt).toLocaleDateString() }));

  return (
    <Box>
      <Button startIcon={<ArrowBackIcon />} onClick={() => navigate("/admin/problems")} sx={{ mb: 3 }} id="back-to-problems-btn">Back to Detected Problems</Button>

      <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "flex-start", mb: 3, flexWrap: "wrap", gap: 2 }}>
        <Box>
          <Stack direction="row" spacing={1.5} sx={{ alignItems: "center", mb: 1 }}>
            <Chip label={problem.status.toUpperCase()} size="small" sx={{ fontWeight: 700, fontSize: "0.7rem", bgcolor: STATUS_COLOR[problem.status], color: "white" }} />
            <Chip label={problem.category.toUpperCase()} size="small" variant="outlined" />
            <Chip label={problem.confidence.toUpperCase()} size="small" variant="outlined" color="info" />
          </Stack>
          <Typography variant="h4" sx={{ fontWeight: 800, mb: 0.5 }}>{problem.title}</Typography>
          <Typography variant="body2" sx={{ color: "text.secondary" }}>{problem.description}</Typography>
        </Box>
        <Stack sx={{ alignItems: "center", textAlign: "center" }}>
          <Typography variant="caption" sx={{ fontWeight: 700, color: "text.secondary", letterSpacing: "0.05em", mb: 0.5 }}>SHADOW SCORE</Typography>
          <Typography variant="h2" sx={{ fontWeight: 900, color: STATUS_COLOR[problem.status], lineHeight: 1 }}>{problem.shadowScore.toFixed(1)}</Typography>
          <Typography variant="caption" sx={{ color: "text.disabled" }}>/ 100 · Evidence Strength</Typography>
          <Stack direction="row" spacing={0.5} sx={{ alignItems: "center", mt: 0.5 }}>
            <TrendIcon trend={problem.trend} />
            <Typography variant="body2" sx={{ fontWeight: 600, textTransform: "capitalize" }}>{problem.trend}</Typography>
          </Stack>
        </Stack>
      </Stack>

      <Alert severity="info" icon={<InfoOutlinedIcon />} sx={{ mb: 3, borderRadius: 2 }}>
        <strong>Shadow Score is NOT a probability.</strong> It represents the strength of evidence that this candidate group describes an emerging campus problem.
      </Alert>

      <Grid container spacing={3}>
        <Grid size={{ xs: 12, md: 6 }}>
          <Card><CardContent sx={{ p: 3 }}>
            <Typography variant="h6" sx={{ fontWeight: 700, mb: 0.5 }}>Evidence Breakdown</Typography>
            <Typography variant="caption" sx={{ color: "text.secondary", display: "block", mb: 2 }}>Six components contributing to the Shadow Score (total weight = 100%)</Typography>
            <EvidenceBar label="Signal Volume"        score={problem.evidence.signalVolume.score}        weight={0.20} count={problem.evidence.signalVolume.count} />
            <EvidenceBar label="Semantic Consistency" score={problem.evidence.semanticConsistency.score} weight={0.20} />
            <EvidenceBar label="Signal Diversity"     score={problem.evidence.diversity.score}            weight={0.15} />
            <EvidenceBar label="Recurrence"           score={problem.evidence.recurrence.score}           weight={0.15} />
            <EvidenceBar label="Trend"                score={problem.evidence.trend.score}                weight={0.15} />
            <EvidenceBar label="Location Consistency" score={problem.evidence.locationConsistency.score}  weight={0.15} />
          </CardContent></Card>
        </Grid>

        <Grid size={{ xs: 12, md: 6 }}>
          <Card sx={{ height: "100%" }}><CardContent sx={{ p: 3 }}>
            <Typography variant="h6" sx={{ fontWeight: 700, mb: 0.5 }}>Why SHADOWNET Detected This</Typography>
            <Typography variant="caption" sx={{ color: "text.secondary", display: "block", mb: 2 }}>Evidence reasons from real signal data</Typography>
            <Stack spacing={1.2}>
              {problem.reasons.map((reason, idx) => (
                <Stack key={idx} direction="row" spacing={1} sx={{ alignItems: "flex-start" }}>
                  <CheckCircleOutlineIcon sx={{ fontSize: 16, color: "success.main", mt: 0.2 }} />
                  <Typography variant="body2">{reason}</Typography>
                </Stack>
              ))}
            </Stack>
            <Divider sx={{ my: 2 }} />
            <Grid container spacing={2}>
              {[{ label: "Signal Count", value: problem.signalCount }, { label: "Confidence", value: problem.confidence }, { label: "Severity", value: problem.severity }, { label: "Algorithm", value: `v${problem.algorithmVersion}` }].map(m => (
                <Grid size={{ xs: 6 }} key={m.label}>
                  <Typography variant="caption" sx={{ color: "text.secondary", display: "block" }}>{m.label.toUpperCase()}</Typography>
                  <Typography variant="body2" sx={{ fontWeight: 700, textTransform: "capitalize" }}>{m.value}</Typography>
                </Grid>
              ))}
            </Grid>
            <Divider sx={{ my: 2 }} />
            <Typography variant="caption" sx={{ color: "text.secondary", display: "block" }}>Candidate Group: <strong>{problem.candidateGroupId}</strong></Typography>
          </CardContent></Card>
        </Grid>

        <Grid size={{ xs: 12 }}>
          <Card><CardContent sx={{ p: 3 }}>
            <Typography variant="h6" sx={{ fontWeight: 700, mb: 0.5 }}>Shadow Score History</Typography>
            <Typography variant="caption" sx={{ color: "text.secondary", display: "block", mb: 2 }}>Every point represents a real evidence calculation — no manufactured data.</Typography>
            {chartData.length === 0 ? (
              <Paper variant="outlined" sx={{ p: 4, textAlign: "center", borderRadius: 2 }}>
                <Typography variant="body2" sx={{ color: "text.secondary" }}>No score history yet. History grows with each analysis run.</Typography>
              </Paper>
            ) : (
              <ResponsiveContainer width="100%" height={240}>
                <LineChart data={chartData} margin={{ top: 8, right: 24, left: 0, bottom: 8 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                  <RechartsTooltip
                    formatter={(value: unknown) => { const n = typeof value === "number" ? value : parseFloat(String(value ?? 0)); return [`${isNaN(n) ? "0.0" : n.toFixed(1)}`, "Shadow Score"]; }}
                    labelFormatter={(label) => { const pt = chartData.find(d => d.name === label); return pt ? `${label} · ${pt.date}` : label; }}
                  />
                  <ReferenceLine y={85} stroke="#d32f2f" strokeDasharray="4 4" label={{ value: "Critical", position: "right", fontSize: 10 }} />
                  <ReferenceLine y={70} stroke="#ed6c02" strokeDasharray="4 4" label={{ value: "Warning",  position: "right", fontSize: 10 }} />
                  <ReferenceLine y={50} stroke="#0288d1" strokeDasharray="4 4" label={{ value: "Emerging", position: "right", fontSize: 10 }} />
                  <Line type="monotone" dataKey="score" stroke="#5c35cc" strokeWidth={2.5} dot={{ r: 5, fill: "#5c35cc" }} activeDot={{ r: 7 }} />
                </LineChart>
              </ResponsiveContainer>
            )}
          </CardContent></Card>
        </Grid>

        <Grid size={{ xs: 12 }}>
          <ExplanationSection problemId={id!} explanation={explanation} onGenerate={handleGenerateExplanation} generating={generating} />
        </Grid>
      </Grid>
    </Box>
  );
};

export default ProblemDetail;

