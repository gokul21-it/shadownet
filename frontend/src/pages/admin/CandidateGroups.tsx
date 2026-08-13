import React, { useState } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  Chip,
  Stack,
  Alert,
  Paper,
  Button,
  Divider,
} from '@mui/material';
import HubOutlinedIcon from '@mui/icons-material/HubOutlined';
import LayersOutlinedIcon from '@mui/icons-material/LayersOutlined';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import type { CandidateGroup } from '../../types';

const CandidateGroups: React.FC = () => {
  // Candidate groups state (starts clean without fake data)
  const [groups] = useState<CandidateGroup[]>([]);

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3, flexWrap: 'wrap', gap: 2 }}>
        <Box>
          <Typography variant="h4" sx={{ fontWeight: 700 }}>
            Candidate Signal Groups
          </Typography>
          <Typography variant="body2" sx={{ color: 'text.secondary' }}>
            Semantic Similarity & Clustering Engine Outputs (Algorithm v1.0.0)
          </Typography>
        </Box>
        <Button variant="outlined" startIcon={<HubOutlinedIcon />} id="run-similarity-analysis-btn">
          Run Similarity Analysis
        </Button>
      </Box>

      {/* Distinction Alert: Candidate Group != Confirmed Problem */}
      <Alert severity="info" icon={<InfoOutlinedIcon />} sx={{ mb: 4, borderRadius: 2 }}>
        <strong>Candidate Groups (Not Confirmed Problems):</strong> Groups identify semantically similar weak signals that may describe the same emerging situation. They are candidate clusters pending further evidence scoring — not confirmed problems.
      </Alert>

      {groups.length === 0 ? (
        <Paper
          variant="outlined"
          sx={{
            p: 6,
            textAlign: 'center',
            bgcolor: 'background.paper',
            borderRadius: 3,
          }}
        >
          <LayersOutlinedIcon sx={{ fontSize: 60, color: 'text.secondary', opacity: 0.4, mb: 2 }} />
          <Typography variant="h6" sx={{ fontWeight: 600, mb: 1 }}>
            No Candidate Signal Groups
          </Typography>
          <Typography variant="body2" sx={{ color: 'text.secondary', maxWidth: 520, mx: 'auto' }}>
            When multiple anonymous student signals exhibit high semantic similarity (score ≥ 0.70) within 72 hours, the grouping engine automatically surfaces them here for administrative review.
          </Typography>
        </Paper>
      ) : (
        <Grid container spacing={3}>
          {groups.map((group) => (
            <Grid size={{ xs: 12, md: 6 }} key={group.id}>
              <Card sx={{ borderLeft: '4px solid #00897B' }}>
                <CardContent sx={{ p: 3 }}>
                  <Stack direction="row" sx={{ justifyContent: 'space-between', alignItems: 'center', mb: 1.5 }}>
                    <Typography variant="h6" sx={{ fontWeight: 700 }}>
                      Group #{group.id}
                    </Typography>
                    <Chip
                      label="Candidate"
                      size="small"
                      color="secondary"
                      sx={{ fontWeight: 700, fontSize: '0.7rem' }}
                    />
                  </Stack>

                  <Typography variant="body2" sx={{ color: 'text.secondary', mb: 2 }}>
                    Category: <strong>{group.category.toUpperCase()}</strong> • Location:{' '}
                    <strong>{group.representativeLocation || 'Campus-wide / Unspecified'}</strong>
                  </Typography>

                  <Divider sx={{ my: 1.5 }} />

                  <Grid container spacing={2} sx={{ mb: 2 }}>
                    <Grid size={{ xs: 6 }}>
                      <Typography variant="caption" sx={{ color: 'text.secondary', display: 'block' }}>
                        SIGNAL COUNT
                      </Typography>
                      <Typography variant="body1" sx={{ fontWeight: 700 }}>
                        {group.signalCount} Signals
                      </Typography>
                    </Grid>
                    <Grid size={{ xs: 6 }}>
                      <Typography variant="caption" sx={{ color: 'text.secondary', display: 'block' }}>
                        AVG SIMILARITY SCORE
                      </Typography>
                      <Typography variant="body1" sx={{ fontWeight: 700, color: 'primary.main' }}>
                        {(group.averageSimilarity * 100).toFixed(1)}%
                      </Typography>
                    </Grid>
                  </Grid>

                  <Typography variant="caption" sx={{ color: 'text.secondary', fontWeight: 600, mb: 1, display: 'block' }}>
                    GROUPING REASONS
                  </Typography>
                  <Stack direction="row" spacing={0.8} useFlexGap sx={{ flexWrap: 'wrap', mb: 2 }}>
                    {group.reasons.map((r) => (
                      <Chip key={r} label={r} size="small" variant="outlined" sx={{ fontSize: '0.7rem' }} />
                    ))}
                  </Stack>

                  <Typography variant="caption" sx={{ color: 'text.secondary', display: 'block' }}>
                    Signal IDs: {group.signalIds.join(', ')}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      )}
    </Box>
  );
};

export default CandidateGroups;
