import React from 'react';
import {
  Box,
  Container,
  Typography,
  Card,
  CardContent,
  Button,
  Stack,
  Alert,
  Divider,
} from '@mui/material';
import AddCircleOutlinedIcon from '@mui/icons-material/AddCircleOutlined';
import ListAltIcon from '@mui/icons-material/ListAlt';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import { useNavigate } from 'react-router-dom';

const StudentDashboard: React.FC = () => {
  const navigate = useNavigate();

  return (
    <Container maxWidth="lg" sx={{ py: { xs: 3, md: 5 } }}>
      {/* Header */}
      <Box sx={{ mb: 4 }}>
        <Typography variant="h4" sx={{ fontWeight: 700, mb: 0.5 }}>
          Student Dashboard
        </Typography>
        <Typography variant="body1" sx={{ color: 'text.secondary' }}>
          Submit anonymous signals and track the status of your reports.
        </Typography>
      </Box>

      <Alert
        severity="info"
        icon={<InfoOutlinedIcon />}
        sx={{ mb: 4, borderRadius: 2 }}
      >
        Your identity is never stored. All signals are fully anonymous. SHADOWNET uses only
        pattern data — not personal information.
      </Alert>

      {/* Quick Actions */}
      <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>
        Quick Actions
      </Typography>
      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2} sx={{ mb: 5 }}>
        <Card
          sx={{
            flex: 1,
            cursor: 'pointer',
            transition: 'transform 0.15s',
            '&:hover': { transform: 'translateY(-3px)' },
          }}
          onClick={() => navigate('/student/submit')}
          id="dashboard-submit-card"
        >
          <CardContent sx={{ textAlign: 'center', py: 4 }}>
            <AddCircleOutlinedIcon sx={{ fontSize: 48, color: 'primary.main', mb: 1.5 }} />
            <Typography variant="h6" sx={{ fontWeight: 700, mb: 0.5 }}>
              Submit a Signal
            </Typography>
            <Typography variant="body2" sx={{ color: 'text.secondary' }}>
              Report a campus issue anonymously in under 30 seconds.
            </Typography>
          </CardContent>
        </Card>

        <Card
          sx={{
            flex: 1,
            cursor: 'pointer',
            transition: 'transform 0.15s',
            '&:hover': { transform: 'translateY(-3px)' },
          }}
          onClick={() => navigate('/student/signals')}
          id="dashboard-my-signals-card"
        >
          <CardContent sx={{ textAlign: 'center', py: 4 }}>
            <ListAltIcon sx={{ fontSize: 48, color: 'secondary.main', mb: 1.5 }} />
            <Typography variant="h6" sx={{ fontWeight: 700, mb: 0.5 }}>
              My Signals
            </Typography>
            <Typography variant="body2" sx={{ color: 'text.secondary' }}>
              View status updates on signals you've previously submitted.
            </Typography>
          </CardContent>
        </Card>
      </Stack>

      <Divider sx={{ mb: 4 }} />

      {/* About */}
      <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>
        About SHADOWNET
      </Typography>
      <Card>
        <CardContent sx={{ p: 3 }}>
          <Typography variant="body1" sx={{ color: 'text.secondary', lineHeight: 1.8 }}>
            SHADOWNET is a college problem early-warning system. Instead of waiting for students
            to file official complaints, we collect anonymous weak signals and use AI pattern
            analysis to detect developing issues — giving college administrators the opportunity
            to act before problems grow.
          </Typography>
          <Button
            variant="outlined"
            color="primary"
            sx={{ mt: 2 }}
            onClick={() => navigate('/')}
            id="dashboard-learn-more-btn"
          >
            Learn More
          </Button>
        </CardContent>
      </Card>
    </Container>
  );
};

export default StudentDashboard;
