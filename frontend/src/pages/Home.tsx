import React from 'react';
import {
  Box,
  Container,
  Typography,
  Button,
  Grid,
  Card,
  CardContent,
  Stack,
  Chip,
} from '@mui/material';
import WifiIcon from '@mui/icons-material/Wifi';
import SchoolIcon from '@mui/icons-material/School';
import ScienceIcon from '@mui/icons-material/Science';
import RestaurantIcon from '@mui/icons-material/Restaurant';
import DirectionsBusIcon from '@mui/icons-material/DirectionsBus';
import LocalLibraryIcon from '@mui/icons-material/LocalLibrary';
import BusinessIcon from '@mui/icons-material/Business';
import PsychologyIcon from '@mui/icons-material/Psychology';
import { useNavigate } from 'react-router-dom';

const categories = [
  { label: 'Wi-Fi / Network', icon: <WifiIcon />, color: '#1565C0' },
  { label: 'Classroom', icon: <SchoolIcon />, color: '#6A1B9A' },
  { label: 'Laboratory', icon: <ScienceIcon />, color: '#00695C' },
  { label: 'Canteen', icon: <RestaurantIcon />, color: '#E65100' },
  { label: 'Transport', icon: <DirectionsBusIcon />, color: '#37474F' },
  { label: 'Library', icon: <LocalLibraryIcon />, color: '#AD1457' },
  { label: 'Infrastructure', icon: <BusinessIcon />, color: '#558B2F' },
  { label: 'Academic', icon: <PsychologyIcon />, color: '#4527A0' },
];

const Home: React.FC = () => {
  const navigate = useNavigate();

  return (
    <Box>
      {/* Hero Section */}
      <Box
        sx={{
          bgcolor: 'primary.main',
          color: 'white',
          py: { xs: 8, md: 12 },
          px: 2,
          position: 'relative',
          overflow: 'hidden',
          '&::after': {
            content: '""',
            position: 'absolute',
            right: -80,
            bottom: -80,
            width: 400,
            height: 400,
            borderRadius: '50%',
            bgcolor: 'rgba(255,255,255,0.04)',
          },
          '&::before': {
            content: '""',
            position: 'absolute',
            left: -120,
            top: -120,
            width: 500,
            height: 500,
            borderRadius: '50%',
            bgcolor: 'rgba(255,255,255,0.03)',
          },
        }}
      >
        <Container maxWidth="md" sx={{ position: 'relative', zIndex: 1 }}>
          <Chip
            label="AI-Powered Early Warning"
            size="small"
            sx={{
              bgcolor: 'rgba(255,255,255,0.15)',
              color: 'white',
              fontWeight: 600,
              mb: 3,
              fontSize: '0.75rem',
              letterSpacing: '0.05em',
            }}
          />
          <Typography
            variant="h2"
            sx={{
              fontWeight: 800,
              mb: 2,
              fontSize: { xs: '2rem', sm: '2.75rem', md: '3.25rem' },
              lineHeight: 1.15,
            }}
          >
            Detect campus problems
            <Box component="span" sx={{ color: '#80CBC4', display: 'block' }}>
              before they escalate.
            </Box>
          </Typography>
          <Typography
            variant="body1"
            sx={{ mb: 4, opacity: 0.85, maxWidth: 540, fontSize: '1.05rem', lineHeight: 1.8 }}
          >
            SHADOWNET collects anonymous weak signals from students and uses AI pattern analysis
            to surface developing problems — Wi-Fi, classrooms, labs, canteen, and more —
            before they become official complaints.
          </Typography>
          <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2}>
            <Button
              variant="contained"
              size="large"
              onClick={() => navigate('/student/submit')}
              sx={{
                bgcolor: 'white',
                color: 'primary.dark',
                fontWeight: 700,
                px: 4,
                '&:hover': { bgcolor: '#E8EAF6' },
              }}
              id="hero-submit-signal-btn"
            >
              Submit a Signal
            </Button>
            <Button
              variant="outlined"
              size="large"
              onClick={() => navigate('/student')}
              sx={{
                borderColor: 'rgba(255,255,255,0.5)',
                color: 'white',
                '&:hover': { borderColor: 'white', bgcolor: 'rgba(255,255,255,0.08)' },
              }}
              id="hero-student-dashboard-btn"
            >
              Student Dashboard
            </Button>
          </Stack>
        </Container>
      </Box>

      {/* How it Works */}
      <Container maxWidth="lg" sx={{ py: { xs: 6, md: 10 } }}>
        <Typography variant="h4" sx={{ fontWeight: 700, textAlign: 'center', mb: 1 }}>
          How SHADOWNET Works
        </Typography>
        <Typography
          variant="body1"
          sx={{ textAlign: 'center', color: 'text.secondary', mb: 6, maxWidth: 560, mx: 'auto' }}
        >
          A transparent, anonymous, and proactive approach to campus problem resolution.
        </Typography>

        <Grid container spacing={3} sx={{ justifyContent: 'center' }}>
          {[
            {
              step: '01',
              title: 'Students Submit Signals',
              desc: 'Anonymously report minor issues — slow Wi-Fi, broken AC, limited library seats — without fear of identification.',
            },
            {
              step: '02',
              title: 'AI Detects Patterns',
              desc: 'SHADOWNET aggregates weak signals and identifies emerging problems using machine learning pattern recognition.',
            },
            {
              step: '03',
              title: 'Admin Takes Action',
              desc: 'College administrators receive prioritized alerts and can investigate and resolve problems proactively.',
            },
          ].map((item) => (
            <Grid size={{ xs: 12, sm: 6, md: 4 }} key={item.step}>
              <Card sx={{ height: '100%', p: 1 }}>
                <CardContent>
                  <Typography
                    sx={{
                      fontWeight: 800,
                      fontSize: '2.5rem',
                      color: 'primary.main',
                      opacity: 0.15,
                      lineHeight: 1,
                      mb: 1,
                    }}
                  >
                    {item.step}
                  </Typography>
                  <Typography variant="h6" sx={{ fontWeight: 700, mb: 1 }}>
                    {item.title}
                  </Typography>
                  <Typography variant="body2" sx={{ color: 'text.secondary', lineHeight: 1.7 }}>
                    {item.desc}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      </Container>

      {/* Categories */}
      <Box sx={{ bgcolor: 'background.paper', py: { xs: 6, md: 10 }, borderTop: '1px solid', borderColor: 'divider' }}>
        <Container maxWidth="lg">
          <Typography variant="h4" sx={{ fontWeight: 700, textAlign: 'center', mb: 1 }}>
            Problem Categories We Monitor
          </Typography>
          <Typography
            variant="body1"
            sx={{ color: 'text.secondary', textAlign: 'center', mb: 6, maxWidth: 500, mx: 'auto' }}
          >
            SHADOWNET monitors signals across all major campus departments.
          </Typography>
          <Grid container spacing={2} sx={{ justifyContent: 'center' }}>
            {categories.map((cat) => (
              <Grid size={{ xs: 6, sm: 4, md: 3 }} key={cat.label}>
                <Card
                  sx={{
                    textAlign: 'center',
                    py: 2.5,
                    px: 1,
                    cursor: 'default',
                    transition: 'transform 0.15s ease',
                    '&:hover': { transform: 'translateY(-3px)' },
                  }}
                >
                  <Box
                    sx={{
                      display: 'inline-flex',
                      p: 1.5,
                      borderRadius: '50%',
                      bgcolor: `${cat.color}14`,
                      color: cat.color,
                      mb: 1.5,
                    }}
                  >
                    {cat.icon}
                  </Box>
                  <Typography variant="body2" sx={{ fontWeight: 600, color: 'text.primary' }}>
                    {cat.label}
                  </Typography>
                </Card>
              </Grid>
            ))}
          </Grid>
        </Container>
      </Box>

      {/* CTA */}
      <Container maxWidth="sm" sx={{ py: { xs: 8, md: 12 }, textAlign: 'center' }}>
        <Typography variant="h4" sx={{ fontWeight: 700, mb: 2 }}>
          Notice something wrong on campus?
        </Typography>
        <Typography variant="body1" sx={{ color: 'text.secondary', mb: 4 }}>
          Your anonymous signal could prevent a bigger problem. It takes less than 30 seconds.
        </Typography>
        <Button
          variant="contained"
          size="large"
          color="primary"
          onClick={() => navigate('/student/submit')}
          sx={{ px: 5, py: 1.5 }}
          id="cta-submit-signal-btn"
        >
          Submit a Signal Now
        </Button>
      </Container>
    </Box>
  );
};

export default Home;
