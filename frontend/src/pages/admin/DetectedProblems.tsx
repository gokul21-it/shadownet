import React, { useState } from 'react';
import {
  Box, Typography, Grid, Card, CardContent, CardActionArea,
  Chip, Stack, Alert, Paper, Button, LinearProgress,
  Divider, Tooltip,
} from '@mui/material';
import TroubleshootIcon from '@mui/icons-material/Troubleshoot';
import TrendingUpIcon from '@mui/icons-material/TrendingUp';
import TrendingFlatIcon from '@mui/icons-material/TrendingFlat';
import TrendingDownIcon from '@mui/icons-material/TrendingDown';
import CheckCircleOutlineIcon from '@mui/icons-material/CheckCircleOutlined';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import { useNavigate } from 'react-router-dom';
import type { DetectedProblem, TrendDirection, ProblemStatus } from '../../types';

// ── Helpers ──────────────────────────────────────────────────────────────────

const STATUS_COLOR: Record<ProblemStatus, 'default' | 'warning' | 'error' | 'info' | 'success'> = {
  candidate: 'default',
  emerging: 'info',
  warning: 'warning',
  critical: 'error',
  resolved: 'success',
};

const SCORE_COLOR = (score: number) => {
  if (score >= 85) return '#d32f2f';
  if (score >= 70) return '#ed6c02';
  if (score >= 50) return '#0288d1';
  return '#757575';
};

const TrendIcon = ({ trend }: { trend: TrendDirection }) => {
  if (trend === 'increasing') return <TrendingUpIcon fontSize="small" sx={{ color: '#d32f2f' }} />;
  if (trend === 'decreasing') return <TrendingDownIcon fontSize="small" sx={{ color: '#2e7d32' }} />;
  return <TrendingFlatIcon fontSize="small" sx={{ color: '#757575' }} />;
};

const TREND_LABEL: Record<TrendDirection, string> = {
  increasing: '↑ Increasing',
  stable: '→ Stable',
  decreasing: '↓ Decreasing',
};

// ── Main Component ────────────────────────────────────────────────────────────

const DetectedProblems: React.FC = () => {
  const navigate = useNavigate();
  const [problems] = useState<DetectedProblem[]>([]);

  const emerging = problems.filter(p => p.status === 'emerging').length;
  const warning = problems.filter(p => p.status === 'warning').length;
  const critical = problems.filter(p => p.status === 'critical').length;

  return (
    <Box>
      {/* Header */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3, flexWrap: 'wrap', gap: 2 }}>
        <Box>
          <Typography variant="h4" sx={{ fontWeight: 700 }}>Detected Problems</Typography>
          <Typography variant="body2" sx={{ color: 'text.secondary' }}>
            Hidden Problem Detection & Shadow Score Engine — Algorithm v1.0.0
          </Typography>
        </Box>
        <Button variant="contained" startIcon={<TroubleshootIcon />} id="run-problem-analysis-btn">
          Run Analysis
        </Button>
      </Box>

      {/* Explainability Alert */}
      <Alert severity="info" icon={<InfoOutlinedIcon />} sx={{ mb: 3, borderRadius: 2 }}>
        <strong>Shadow Score</strong> represents <em>evidence strength</em> of an emerging campus problem — not probability of failure or any prediction. Only signals with strong semantic consistency, multi-day recurrence, and volume contribute to a detection.
      </Alert>

      {/* Summary Stats */}
      <Grid container spacing={2} sx={{ mb: 4 }}>
        {[
          { label: 'Emerging', count: emerging, color: '#0288d1' },
          { label: 'Warning', count: warning, color: '#ed6c02' },
          { label: 'Critical', count: critical, color: '#d32f2f' },
          { label: 'Total', count: problems.length, color: '#5c35cc' },
        ].map(stat => (
          <Grid size={{ xs: 6, md: 3 }} key={stat.label}>
            <Paper sx={{ p: 2, textAlign: 'center', borderTop: `4px solid ${stat.color}` }}>
              <Typography variant="h3" sx={{ fontWeight: 800, color: stat.color }}>{stat.count}</Typography>
              <Typography variant="body2" sx={{ color: 'text.secondary' }}>{stat.label}</Typography>
            </Paper>
          </Grid>
        ))}
      </Grid>

      {/* Problem Cards */}
      {problems.length === 0 ? (
        <Paper variant="outlined" sx={{ p: 6, textAlign: 'center', borderRadius: 3 }}>
          <TroubleshootIcon sx={{ fontSize: 60, color: 'text.secondary', opacity: 0.3, mb: 2 }} />
          <Typography variant="h6" sx={{ fontWeight: 600, mb: 1 }}>No Detected Problems</Typography>
          <Typography variant="body2" sx={{ color: 'text.secondary', maxWidth: 520, mx: 'auto' }}>
            When Candidate Signal Groups reach a Shadow Score ≥ 50, they surface here as Detected Problems with full evidence transparency. Run the analysis to evaluate current candidate groups.
          </Typography>
        </Paper>
      ) : (
        <Grid container spacing={3}>
          {problems.map(problem => (
            <Grid size={{ xs: 12, md: 6, lg: 4 }} key={problem.id}>
              <Card sx={{ height: '100%', borderLeft: `4px solid ${SCORE_COLOR(problem.shadowScore)}` }}>
                <CardActionArea onClick={() => navigate(`/admin/problems/${problem.id}`)} sx={{ height: '100%' }}>
                  <CardContent sx={{ p: 3 }}>

                    {/* Status & Trend */}
                    <Stack direction="row" sx={{ justifyContent: 'space-between', alignItems: 'center', mb: 1.5 }}>
                      <Chip
                        label={problem.status.toUpperCase()}
                        size="small"
                        color={STATUS_COLOR[problem.status]}
                        sx={{ fontWeight: 700, fontSize: '0.68rem' }}
                      />
                      <Stack direction="row" spacing={0.5} sx={{ alignItems: 'center' }}>
                        <TrendIcon trend={problem.trend} />
                        <Typography variant="caption" sx={{ color: 'text.secondary' }}>
                          {TREND_LABEL[problem.trend]}
                        </Typography>
                      </Stack>
                    </Stack>

                    {/* Title */}
                    <Typography variant="h6" sx={{ fontWeight: 700, mb: 0.5, lineHeight: 1.3 }}>
                      {problem.title}
                    </Typography>
                    <Typography variant="caption" sx={{ color: 'text.secondary' }}>
                      {problem.category.toUpperCase()} • {problem.location || 'Campus-wide'}
                    </Typography>

                    <Divider sx={{ my: 1.5 }} />

                    {/* Shadow Score */}
                    <Box sx={{ mb: 1.5 }}>
                      <Stack direction="row" sx={{ justifyContent: 'space-between', mb: 0.5 }}>
                        <Typography variant="caption" sx={{ fontWeight: 600, color: 'text.secondary' }}>
                          SHADOW SCORE (EVIDENCE STRENGTH)
                        </Typography>
                        <Typography variant="caption" sx={{ fontWeight: 800, color: SCORE_COLOR(problem.shadowScore) }}>
                          {problem.shadowScore.toFixed(1)} / 100
                        </Typography>
                      </Stack>
                      <Tooltip title={`Shadow Score: ${problem.shadowScore.toFixed(1)} — Evidence Strength`}>
                        <LinearProgress
                          variant="determinate"
                          value={problem.shadowScore}
                          sx={{
                            height: 8,
                            borderRadius: 4,
                            bgcolor: 'grey.100',
                            '& .MuiLinearProgress-bar': { bgcolor: SCORE_COLOR(problem.shadowScore), borderRadius: 4 },
                          }}
                        />
                      </Tooltip>
                    </Box>

                    {/* Metadata */}
                    <Grid container spacing={1} sx={{ mb: 1.5 }}>
                      <Grid size={{ xs: 4 }}>
                        <Typography variant="caption" sx={{ color: 'text.secondary', display: 'block' }}>SIGNALS</Typography>
                        <Typography variant="body2" sx={{ fontWeight: 700 }}>{problem.signalCount}</Typography>
                      </Grid>
                      <Grid size={{ xs: 4 }}>
                        <Typography variant="caption" sx={{ color: 'text.secondary', display: 'block' }}>CONFIDENCE</Typography>
                        <Typography variant="body2" sx={{ fontWeight: 700, textTransform: 'capitalize' }}>{problem.confidence}</Typography>
                      </Grid>
                      <Grid size={{ xs: 4 }}>
                        <Typography variant="caption" sx={{ color: 'text.secondary', display: 'block' }}>SEVERITY</Typography>
                        <Typography variant="body2" sx={{ fontWeight: 700, textTransform: 'capitalize' }}>{problem.severity}</Typography>
                      </Grid>
                    </Grid>

                    {/* Evidence Reasons */}
                    <Typography variant="caption" sx={{ color: 'text.secondary', fontWeight: 600, mb: 0.5, display: 'block' }}>
                      WHY SHADOWNET DETECTED THIS
                    </Typography>
                    <Stack spacing={0.4}>
                      {problem.reasons.slice(0, 3).map((r, idx) => (
                        <Stack key={idx} direction="row" spacing={0.5} sx={{ alignItems: 'center' }}>
                          <CheckCircleOutlineIcon sx={{ fontSize: 12, color: 'success.main' }} />
                          <Typography variant="caption" sx={{ color: 'text.secondary' }}>{r}</Typography>
                        </Stack>
                      ))}
                    </Stack>
                  </CardContent>
                </CardActionArea>
              </Card>
            </Grid>
          ))}
        </Grid>
      )}
    </Box>
  );
};

export default DetectedProblems;
