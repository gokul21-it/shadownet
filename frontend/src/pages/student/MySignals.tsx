import React from 'react';
import {
  Container,
  Typography,
  Box,
  Button,
  Paper,
} from '@mui/material';
import SignalCellularAltIcon from '@mui/icons-material/SignalCellularAlt';
import { useNavigate } from 'react-router-dom';

const MySignals: React.FC = () => {
  const navigate = useNavigate();

  return (
    <Container maxWidth="md" sx={{ py: { xs: 3, md: 5 } }}>
      <Box sx={{ mb: 3 }}>
        <Typography variant="h4" sx={{ fontWeight: 700, mb: 0.5 }}>
          My Submitted Signals
        </Typography>
        <Typography variant="body1" sx={{ color: 'text.secondary' }}>
          Track active signals submitted during your current browser session.
        </Typography>
      </Box>

      <Paper
        variant="outlined"
        sx={{
          p: 6,
          textAlign: 'center',
          bgcolor: 'background.paper',
          borderRadius: 3,
        }}
      >
        <SignalCellularAltIcon sx={{ fontSize: 60, color: 'text.secondary', opacity: 0.4, mb: 2 }} />
        <Typography variant="h6" sx={{ fontWeight: 600, mb: 1 }}>
          No Local Signals Recorded
        </Typography>
        <Typography variant="body2" sx={{ color: 'text.secondary', maxWidth: 480, mx: 'auto', mb: 3 }}>
          Because SHADOWNET emphasizes privacy and anonymity, signals are submitted without tracking profiles. Once database integration is connected, local session receipts will display here.
        </Typography>
        <Button
          variant="contained"
          onClick={() => navigate('/student/submit')}
          id="my-signals-submit-new-btn"
        >
          Submit a New Signal
        </Button>
      </Paper>
    </Container>
  );
};

export default MySignals;
