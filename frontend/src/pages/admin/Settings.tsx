import React from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Stack,
  TextField,
  Switch,
  FormControlLabel,
  Button,
  Divider,
} from '@mui/material';

const Settings: React.FC = () => {
  return (
    <Box>
      <Box sx={{ mb: 3 }}>
        <Typography variant="h4" sx={{ fontWeight: 700 }}>
          Platform Settings
        </Typography>
        <Typography variant="body2" sx={{ color: 'text.secondary' }}>
          Configure notification thresholds, Firebase connections, and system behavior
        </Typography>
      </Box>

      <Stack spacing={3} sx={{ maxWidth: 800 }}>
        <Card>
          <CardContent sx={{ p: 3 }}>
            <Typography variant="h6" sx={{ fontWeight: 700, mb: 2 }}>
              Detection Sensitivity & Clustering Thresholds
            </Typography>
            <Stack spacing={2.5}>
              <TextField
                fullWidth
                label="Minimum Weak Signal Threshold (Per Location/Category)"
                type="number"
                defaultValue={3}
                helperText="Number of similar signals required within 48 hours to trigger a problem cluster flag"
                id="setting-threshold-input"
              />

              <FormControlLabel
                control={<Switch defaultChecked color="primary" />}
                label="Automatic Problem Cluster Flagging"
              />
              <FormControlLabel
                control={<Switch defaultChecked color="primary" />}
                label="Enable Real-Time Email Alerts to Department Leads"
              />
            </Stack>
          </CardContent>
        </Card>

        <Card>
          <CardContent sx={{ p: 3 }}>
            <Typography variant="h6" sx={{ fontWeight: 700, mb: 2 }}>
              Firebase Integration Status
            </Typography>
            <Typography variant="body2" sx={{ color: 'text.secondary', mb: 2 }}>
              Firebase Firestore and Auth configurations are loaded via environment variables (.env).
            </Typography>
            <Divider sx={{ my: 2 }} />
            <Button variant="outlined" color="primary" id="settings-save-btn">
              Save Configuration
            </Button>
          </CardContent>
        </Card>
      </Stack>
    </Box>
  );
};

export default Settings;
