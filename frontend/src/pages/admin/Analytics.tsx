import React, { useState, useEffect } from "react";
import {
  Box, Typography, Card, CardContent, Grid, Alert, Paper,
  Stack, CircularProgress,
} from "@mui/material";
import {
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis,
  Tooltip as RechartsTooltip, PieChart, Pie, Cell, Legend, CartesianGrid,
} from "recharts";
import BarChartIcon from "@mui/icons-material/BarChart";
import { getAnalyticsSummary } from "../../services/api";

const CATEGORY_COLORS: Record<string, string> = {
  wifi_network: "#7c5cfc",
  classroom:    "#0288d1",
  laboratory:   "#ed6c02",
  canteen:      "#2e7d32",
  transport:    "#d32f2f",
  library:      "#9c27b0",
  infrastructure:"#009688",
  other:        "#757575",
};

const RISK_COLORS: Record<string, string> = {
  critical: "#d32f2f",
  high:     "#ef5350",
  medium:   "#ffa726",
  low:      "#66bb6a",
  insufficient_data: "#bdbdbd",
};

interface AnalyticsData {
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
}

const Analytics: React.FC = () => {
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getAnalyticsSummary()
      .then((res) => setData(res.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <Box sx={{ display: "flex", justifyContent: "center", mt: 10 }}>
        <CircularProgress />
      </Box>
    );
  }

  const categoryChartData = Object.entries(data?.categoryDistribution || {}).map(([key, count]) => ({
    name: key.toUpperCase().replace("_", " "),
    count: Number(count),
    fill: CATEGORY_COLORS[key] || "#5c35cc",
  }));

  const riskChartData = Object.entries(data?.earlyRiskDistribution || {}).map(([key, count]) => ({
    name: key.toUpperCase().replace("_", " "),
    value: Number(count),
    fill: RISK_COLORS[key] || "#757575",
  }));

  const trendChartData = Object.entries(data?.trendDistribution || {}).map(([key, count]) => ({
    name: key.toUpperCase(),
    value: Number(count),
  }));

  const hasData = (data?.totalDetectedProblems || 0) > 0;

  return (
    <Box>
      <Box sx={{ mb: 3 }}>
        <Typography variant="h4" sx={{ fontWeight: 700 }}>
          Analytics & Trends
        </Typography>
        <Typography variant="body2" sx={{ color: "text.secondary" }}>
          Live campus signal distribution, early risk telemetry, and category analytics
        </Typography>
      </Box>

      <Alert severity="info" sx={{ mb: 4, borderRadius: 2 }}>
        All charts display live aggregated metrics computed directly from Firestore. Strictly zero hardcoded or fake statistics.
      </Alert>

      {/* Summary Chips */}
      {data && (
        <Grid container spacing={2.5} sx={{ mb: 4 }}>
          {[
            { label: "Total Problems", value: data.totalDetectedProblems, color: "#5c35cc" },
            { label: "Total Signals Analyzed", value: data.totalSignalsInvolved, color: "#0288d1" },
            { label: "Avg Shadow Score", value: `${data.averageShadowScore}/100`, color: "#ed6c02" },
            { label: "Avg Early Risk", value: `${data.averageEarlyRiskScore}/100`, color: "#d32f2f" },
          ].map((m) => (
            <Grid size={{ xs: 12, sm: 6, md: 3 }} key={m.label}>
              <Card sx={{ borderLeft: `4px solid ${m.color}` }}>
                <CardContent sx={{ p: 2.5 }}>
                  <Typography variant="caption" sx={{ color: "text.secondary", fontWeight: 600 }}>
                    {m.label.toUpperCase()}
                  </Typography>
                  <Typography variant="h4" sx={{ fontWeight: 800, color: m.color, mt: 0.5 }}>
                    {m.value}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      )}

      {!hasData ? (
        <Paper variant="outlined" sx={{ p: 6, textAlign: "center", borderRadius: 3 }}>
          <BarChartIcon sx={{ fontSize: 56, color: "text.disabled", mb: 1.5 }} />
          <Typography variant="h6" sx={{ fontWeight: 700, mb: 1 }}>Awaiting Telemetry Data</Typography>
          <Typography variant="body2" sx={{ color: "text.secondary" }}>
            Submit anonymous student signals and run full analysis from the Admin Dashboard to populate live analytics.
          </Typography>
        </Paper>
      ) : (
        <Grid container spacing={3}>
          {/* Category Distribution */}
          <Grid size={{ xs: 12, md: 6 }}>
            <Card sx={{ height: "100%" }}>
              <CardContent sx={{ p: 3 }}>
                <Typography variant="h6" sx={{ fontWeight: 700, mb: 0.5 }}>
                  Category Problem Distribution
                </Typography>
                <Typography variant="caption" sx={{ color: "text.secondary", display: "block", mb: 2 }}>
                  Count of detected problems categorized by campus area
                </Typography>
                <ResponsiveContainer width="100%" height={260}>
                  <BarChart data={categoryChartData} margin={{ top: 10, right: 20, left: -10, bottom: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                    <XAxis dataKey="name" tick={{ fontSize: 10 }} interval={0} angle={-15} textAnchor="end" />
                    <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                    <RechartsTooltip />
                    <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                      {categoryChartData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.fill} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </Grid>

          {/* Early Risk Distribution */}
          <Grid size={{ xs: 12, md: 6 }}>
            <Card sx={{ height: "100%" }}>
              <CardContent sx={{ p: 3 }}>
                <Typography variant="h6" sx={{ fontWeight: 700, mb: 0.5 }}>
                  Early Risk Level Breakdown
                </Typography>
                <Typography variant="caption" sx={{ color: "text.secondary", display: "block", mb: 2 }}>
                  Problems grouped by observed trajectory severity
                </Typography>
                <ResponsiveContainer width="100%" height={260}>
                  <PieChart>
                    <Pie
                      data={riskChartData.filter((d: { value: number }) => d.value > 0)}
                      cx="50%"
                      cy="50%"
                      outerRadius={80}
                      dataKey="value"
                      label={({ name, value }) => `${name}: ${value}`}
                    >
                      {riskChartData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.fill} />
                      ))}
                    </Pie>
                    <RechartsTooltip />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </Grid>

          {/* Trend Direction Breakdown */}
          <Grid size={{ xs: 12 }}>
            <Card>
              <CardContent sx={{ p: 3 }}>
                <Typography variant="h6" sx={{ fontWeight: 700, mb: 0.5 }}>
                  Observed Trend Directions
                </Typography>
                <Typography variant="caption" sx={{ color: "text.secondary", display: "block", mb: 2 }}>
                  Count of problems displaying increasing, stable, or decreasing activity
                </Typography>
                <Stack direction="row" spacing={3} sx={{ flexWrap: "wrap", gap: 3 }}>
                  {trendChartData.map((t) => (
                    <Paper key={t.name} variant="outlined" sx={{ p: 2.5, flex: 1, minWidth: 160, textAlign: "center", borderRadius: 2 }}>
                      <Typography variant="caption" sx={{ color: "text.secondary", fontWeight: 700 }}>
                        {t.name}
                      </Typography>
                      <Typography
                        variant="h3"
                        sx={{
                          fontWeight: 800,
                          mt: 0.5,
                          color: t.name === "INCREASING" ? "#ef5350" : t.name === "DECREASING" ? "#66bb6a" : "#ffa726",
                        }}
                      >
                        {t.value}
                      </Typography>
                    </Paper>
                  ))}
                </Stack>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}
    </Box>
  );
};

export default Analytics;
