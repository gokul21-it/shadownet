import React, { useState, useEffect } from "react";
import {
  Box, Typography, Grid, Card, CardContent, Button, Paper,
  Chip, Stack, Alert, Divider, CircularProgress,
} from "@mui/material";
import WarningAmberIcon from "@mui/icons-material/WarningAmber";
import SensorsIcon from "@mui/icons-material/Sensors";
import LayersIcon from "@mui/icons-material/Layers";
import TroubleshootIcon from "@mui/icons-material/Troubleshoot";
import AutoAwesomeIcon from "@mui/icons-material/AutoAwesome";
import PlayArrowIcon from "@mui/icons-material/PlayArrow";
import CheckCircleOutlineIcon from "@mui/icons-material/CheckCircleOutlined";
import { useNavigate } from "react-router-dom";
import { getAnalyticsSummary, runFullAnalysis } from "../../services/api";
import type { AttentionPriority } from "../../types";

const PRIORITY_COLOR: Record<AttentionPriority, { bg: string; text: string; label: string }> = {
  normal:         { bg: "#e0e0e0", text: "#424242", label: "NORMAL" },
  watch:          { bg: "#fff3e0", text: "#e65100", label: "WATCH" },
  high_attention: { bg: "#fff8e1", text: "#f57f17", label: "HIGH ATTENTION" },
  urgent_review:  { bg: "#ffebee", text: "#c62828", label: "URGENT REVIEW" },
};

interface AnalyticsSummaryData {
  totalDetectedProblems: number;
  totalSignalsInvolved: number;
  averageShadowScore: number;
  averageEarlyRiskScore: number;
  statusDistribution: Record<string, number>;
  categoryDistribution: Record<string, number>;
  trendDistribution: Record<string, number>;
  earlyRiskDistribution: Record<string, number>;
  attentionPriorityDistribution: Record<string, number>;
  problemsRequiringReview: number;
  topProblems: Array<{
    id: string;
    title: string;
    category: string;
    location?: string;
    status: string;
    shadowScore: number;
    earlyRiskScore: number;
    earlyRiskLevel: string;
    trend: string;
    confidence: string;
    attentionPriority: AttentionPriority;
    signalCount: number;
    updatedAt: string;
  }>;
}

const AdminDashboard: React.FC = () => {
  const navigate = useNavigate();
  const [data, setData] = useState<AnalyticsSummaryData | null>(null);
  const [loading, setLoading] = useState(true);
  const [runningAnalysis, setRunningAnalysis] = useState(false);

  const fetchSummary = async () => {
    try {
      const res = await getAnalyticsSummary();
      setData(res.data);
    } catch {
      // API unavailable or unauthenticated
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSummary();
  }, []);

  const handleRunFullAnalysis = async () => {
    setRunningAnalysis(true);
    try {
      const res = await runFullAnalysis();
      setData(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setRunningAnalysis(false);
    }
  };

  const totalDetected = data?.totalDetectedProblems ?? 0;
  const emerging      = data?.statusDistribution?.emerging ?? 0;
  const warning       = data?.statusDistribution?.warning ?? 0;
  const critical      = data?.statusDistribution?.critical ?? 0;
  const urgentCount   = data?.attentionPriorityDistribution?.urgent_review ?? 0;

  const metricCards = [
    {
      label: "System Status",
      value: "ONLINE",
      color: "#2e7d32",
      icon: <SensorsIcon sx={{ fontSize: 32, color: "#2e7d32" }} />,
      isText: true,
    },
    {
      label: "Total Problems",
      value: totalDetected,
      color: "#5c35cc",
      icon: <LayersIcon sx={{ fontSize: 32, color: "#5c35cc" }} />,
    },
    {
      label: "Emerging Problems",
      value: emerging,
      color: "#0288d1",
      icon: <TroubleshootIcon sx={{ fontSize: 32, color: "#0288d1" }} />,
    },
    {
      label: "Requires Review",
      value: data?.problemsRequiringReview ?? 0,
      color: urgentCount > 0 ? "#d32f2f" : "#ed6c02",
      icon: <WarningAmberIcon sx={{ fontSize: 32, color: urgentCount > 0 ? "#d32f2f" : "#ed6c02" }} />,
    },
  ];

  return (
    <Box>
      {/* Header */}
      <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "center", mb: 3, flexWrap: "wrap", gap: 2 }}>
        <Box>
          <Typography variant="h4" sx={{ fontWeight: 700 }}>System Overview</Typography>
          <Typography variant="body2" sx={{ color: "text.secondary" }}>
            SHADOWNET — College AI Early-Warning Operations Center
          </Typography>
        </Box>
        <Stack direction="row" spacing={1.5}>
          <Button
            id="run-full-analysis-btn"
            variant="contained"
            color="secondary"
            startIcon={runningAnalysis ? <CircularProgress size={16} color="inherit" /> : <PlayArrowIcon />}
            onClick={handleRunFullAnalysis}
            disabled={runningAnalysis}
          >
            {runningAnalysis ? "Analyzing Pipeline..." : "Run Full Pipeline Analysis"}
          </Button>
          <Button variant="outlined" startIcon={<LayersIcon />} onClick={() => navigate("/admin/candidate-groups")} id="view-candidate-groups-btn">
            Candidate Groups
          </Button>
          <Button variant="contained" startIcon={<WarningAmberIcon />} onClick={() => navigate("/admin/problems")} id="admin-view-problems-btn">
            Detected Problems
          </Button>
        </Stack>
      </Stack>

      {/* Status Alert */}
      <Alert
        severity={totalDetected === 0 ? "info" : critical > 0 ? "error" : "warning"}
        sx={{ mb: 4, borderRadius: 2 }}
      >
        {totalDetected === 0
          ? "No hidden problems detected. System is monitoring anonymous student signals. All metrics display real values — 0 means no activity yet."
          : `${totalDetected} problem(s) detected across campus. ${critical} critical, ${warning} warning, ${emerging} emerging. ${data?.problemsRequiringReview ?? 0} require admin attention.`}
      </Alert>

      {/* Intelligence Summary Banner */}
      {data && (
        <Card sx={{ mb: 4, bgcolor: "#0a0f1e", color: "white", borderRadius: 3 }}>
          <CardContent sx={{ p: 3 }}>
            <Stack direction="row" spacing={1} sx={{ alignItems: "center", mb: 1.5 }}>
              <AutoAwesomeIcon sx={{ color: "#7c5cfc" }} />
              <Typography variant="overline" sx={{ color: "#7c5cfc", fontWeight: 700, letterSpacing: "0.1em" }}>
                SHADOWNET INTELLIGENCE SUMMARY
              </Typography>
            </Stack>
            <Typography variant="body1" sx={{ color: "rgba(255,255,255,0.85)", mb: 2 }}>
              SHADOWNET is tracking <strong>{totalDetected}</strong> detected problem(s) built from <strong>{data.totalSignalsInvolved}</strong> anonymous student signal(s).
              The current average Shadow Score is <strong>{data.averageShadowScore}/100</strong> and average Early Risk is <strong>{data.averageEarlyRiskScore}/100</strong>.
            </Typography>
            <Stack direction="row" sx={{ flexWrap: "wrap", gap: 1.5 }}>
              <Chip label={`${data.trendDistribution?.increasing ?? 0} Increasing Trend`} size="small" sx={{ bgcolor: "#ef5350", color: "white", fontWeight: 700 }} />
              <Chip label={`${data.earlyRiskDistribution?.high ?? 0} High Early Risk`} size="small" sx={{ bgcolor: "#ffa726", color: "white", fontWeight: 700 }} />
              <Chip label={`${data.attentionPriorityDistribution?.urgent_review ?? 0} Urgent Review`} size="small" sx={{ bgcolor: "#d32f2f", color: "white", fontWeight: 700 }} />
              <Chip label={`${data.problemsRequiringReview} Require Attention`} size="small" sx={{ bgcolor: "#7c5cfc", color: "white", fontWeight: 700 }} />
            </Stack>
          </CardContent>
        </Card>
      )}

      {/* Metric Cards */}
      <Grid container spacing={2.5} sx={{ mb: 4 }}>
        {metricCards.map(m => (
          <Grid size={{ xs: 12, sm: 6, md: 3 }} key={m.label}>
            <Card sx={{ borderLeft: `4px solid ${m.color}` }}>
              <CardContent>
                <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "center" }}>
                  <Box>
                    <Typography variant="caption" sx={{ color: "text.secondary", fontWeight: 600 }}>
                      {m.label.toUpperCase()}
                    </Typography>
                    {m.isText
                      ? <Typography variant="h6" sx={{ fontWeight: 700, color: m.color, mt: 0.5 }}>{m.value}</Typography>
                      : <Typography variant="h3" sx={{ fontWeight: 800, color: m.color, lineHeight: 1.2, mt: 0.5 }}>{m.value}</Typography>
                    }
                  </Box>
                  {m.icon}
                </Stack>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Pipeline Status */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {[
          { label: "Signal Processing Engine", status: "Active", desc: "Step 3 — Normalizes, extracts keywords & sentiment from new signals." },
          { label: "Semantic Similarity Engine", status: "Active", desc: "Step 4 — Groups semantically similar signals into candidate groups." },
          { label: "Shadow Score & Early Risk Engine", status: "Active", desc: "Steps 5 & 6 — Calculates evidence strength and observed risk trajectory." },
          { label: "AI Explainability Engine", status: "Active", desc: "Step 7 — Generates deterministic, human-readable explanations & attention priority." },
        ].map(p => (
          <Grid size={{ xs: 12, sm: 6, md: 3 }} key={p.label}>
            <Card variant="outlined" sx={{ height: "100%" }}>
              <CardContent>
                <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "center", mb: 1 }}>
                  <Typography variant="subtitle2" sx={{ fontWeight: 700, fontSize: "0.8rem" }}>{p.label}</Typography>
                  <Chip label={p.status} size="small" color="success" sx={{ fontWeight: 700, fontSize: "0.65rem" }} />
                </Stack>
                <Typography variant="caption" sx={{ color: "text.secondary" }}>{p.desc}</Typography>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Top Prioritized Problems */}
      <Card>
        <CardContent sx={{ p: 3 }}>
          <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "center", mb: 2 }}>
            <Box>
              <Typography variant="h6" sx={{ fontWeight: 700 }}>Top Prioritized Problems</Typography>
              <Typography variant="caption" sx={{ color: "text.secondary" }}>
                Ordered by Attention Priority, Early Risk, and Shadow Score
              </Typography>
            </Box>
            <Button size="small" onClick={() => navigate("/admin/problems")}>View All Problems</Button>
          </Stack>

          {loading ? (
            <Box sx={{ display: "flex", justifyContent: "center", py: 4 }}><CircularProgress size={24} /></Box>
          ) : !data || data.topProblems.length === 0 ? (
            <Paper variant="outlined" sx={{ p: 4, textAlign: "center", borderRadius: 2 }}>
              <CheckCircleOutlineIcon sx={{ fontSize: 40, color: "text.disabled", mb: 1 }} />
              <Typography variant="body2" sx={{ color: "text.secondary" }}>
                No detected problems yet. Submit test signals, then click "Run Full Pipeline Analysis".
              </Typography>
            </Paper>
          ) : (
            data.topProblems.map(p => {
              const priority = PRIORITY_COLOR[p.attentionPriority] ?? PRIORITY_COLOR.normal;
              return (
                <Box
                  key={p.id}
                  sx={{ py: 1.5, cursor: "pointer", "&:hover": { bgcolor: "action.hover" }, px: 1, borderRadius: 1 }}
                  onClick={() => navigate(`/admin/problems/${p.id}`)}
                >
                  <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 1 }}>
                    <Box sx={{ flex: 1, minWidth: 240 }}>
                      <Stack direction="row" spacing={1} sx={{ alignItems: "center", mb: 0.5 }}>
                        <Chip label={priority.label} size="small" sx={{ bgcolor: priority.bg, color: priority.text, fontWeight: 700, fontSize: "0.65rem", height: 20 }} />
                        <Typography variant="subtitle2" sx={{ fontWeight: 700 }}>{p.title}</Typography>
                      </Stack>
                      <Typography variant="caption" sx={{ color: "text.secondary" }}>
                        {p.category.toUpperCase()} • {p.signalCount} signals {p.location ? `• ${p.location}` : ""} • Trend: {p.trend}
                      </Typography>
                    </Box>
                    <Stack direction="row" spacing={3} sx={{ alignItems: "center" }}>
                      <Box sx={{ textAlign: "center" }}>
                        <Typography variant="caption" sx={{ color: "text.secondary", display: "block" }}>SCORE</Typography>
                        <Typography variant="body1" sx={{ fontWeight: 800, color: p.shadowScore >= 80 ? "#d32f2f" : "#0288d1" }}>{p.shadowScore.toFixed(1)}</Typography>
                      </Box>
                      <Box sx={{ textAlign: "center" }}>
                        <Typography variant="caption" sx={{ color: "text.secondary", display: "block" }}>RISK</Typography>
                        <Typography variant="body1" sx={{ fontWeight: 800, color: p.earlyRiskScore >= 75 ? "#ef5350" : "#66bb6a" }}>{p.earlyRiskScore.toFixed(1)}</Typography>
                      </Box>
                    </Stack>
                  </Stack>
                  <Divider sx={{ mt: 1.5 }} />
                </Box>
              );
            })
          )}
        </CardContent>
      </Card>
    </Box>
  );
};

export default AdminDashboard;

