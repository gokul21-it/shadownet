import { createTheme } from '@mui/material/styles';

const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#1A237E',       // Deep indigo — professional authority
      light: '#3949AB',
      dark: '#0D1542',
      contrastText: '#FFFFFF',
    },
    secondary: {
      main: '#00897B',       // Teal — signals "active monitoring"
      light: '#4DB6AC',
      dark: '#005F55',
      contrastText: '#FFFFFF',
    },
    error: {
      main: '#C62828',
    },
    warning: {
      main: '#E65100',
    },
    info: {
      main: '#0277BD',
    },
    success: {
      main: '#2E7D32',
    },
    background: {
      default: '#F5F6FA',
      paper: '#FFFFFF',
    },
    text: {
      primary: '#1A1A2E',
      secondary: '#4A4A6A',
    },
    divider: '#E0E0EE',
  },
  typography: {
    fontFamily: '"Inter", "Roboto", "Helvetica Neue", Arial, sans-serif',
    h1: { fontWeight: 700, letterSpacing: '-0.02em' },
    h2: { fontWeight: 700, letterSpacing: '-0.01em' },
    h3: { fontWeight: 600, letterSpacing: '-0.01em' },
    h4: { fontWeight: 600 },
    h5: { fontWeight: 600 },
    h6: { fontWeight: 600 },
    subtitle1: { fontWeight: 500 },
    subtitle2: { fontWeight: 500, color: '#4A4A6A' },
    body1: { lineHeight: 1.7 },
    body2: { lineHeight: 1.6 },
    button: { fontWeight: 600, textTransform: 'none', letterSpacing: '0.02em' },
  },
  shape: {
    borderRadius: 10,
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          padding: '8px 20px',
          boxShadow: 'none',
          '&:hover': { boxShadow: '0 2px 8px rgba(26,35,126,0.18)' },
        },
        contained: {
          '&:hover': { boxShadow: '0 4px 12px rgba(26,35,126,0.22)' },
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: 14,
          boxShadow: '0 1px 4px rgba(26,35,126,0.07), 0 4px 16px rgba(26,35,126,0.06)',
          border: '1px solid #E8EAF6',
          transition: 'box-shadow 0.2s ease',
          '&:hover': {
            boxShadow: '0 4px 20px rgba(26,35,126,0.12)',
          },
        },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: { fontWeight: 600, borderRadius: 6 },
      },
    },
    MuiTextField: {
      styleOverrides: {
        root: {
          '& .MuiOutlinedInput-root': {
            borderRadius: 8,
          },
        },
      },
    },
    MuiAppBar: {
      styleOverrides: {
        root: {
          boxShadow: '0 1px 4px rgba(26,35,126,0.1)',
        },
      },
    },
    MuiDrawer: {
      styleOverrides: {
        paper: {
          borderRight: '1px solid #E8EAF6',
        },
      },
    },
    MuiListItemButton: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          margin: '2px 8px',
          '&.Mui-selected': {
            backgroundColor: '#E8EAF6',
            color: '#1A237E',
            fontWeight: 700,
            '&:hover': { backgroundColor: '#C5CAE9' },
          },
        },
      },
    },
  },
});

export default theme;
