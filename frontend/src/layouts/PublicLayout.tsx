import { Box } from '@mui/material';
import NavBar from '../components/NavBar';
import { Outlet } from 'react-router-dom';

const PublicLayout: React.FC = () => {
  return (
    <Box
      sx={{
        display: 'flex',
        flexDirection: 'column',
        minHeight: '100vh',
        bgcolor: 'background.default',
      }}
    >
      <NavBar />
      <Box component="main" sx={{ flex: 1 }}>
        <Outlet />
      </Box>
      <Box
        component="footer"
        sx={{
          py: 3,
          textAlign: 'center',
          bgcolor: 'background.paper',
          borderTop: '1px solid',
          borderColor: 'divider',
          color: 'text.secondary',
          fontSize: '0.8rem',
        }}
      >
        © {new Date().getFullYear()} SHADOWNET — All rights reserved. Detect problems before they become complaints.
      </Box>
    </Box>
  );
};

export default PublicLayout;
