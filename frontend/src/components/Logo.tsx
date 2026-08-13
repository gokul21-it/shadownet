import React from 'react';
import { Typography, Box } from '@mui/material';
import { Link } from 'react-router-dom';

interface LogoProps {
  variant?: 'full' | 'compact';
  linkTo?: string;
  light?: boolean; // true = white text for dark backgrounds
}

const Logo: React.FC<LogoProps> = ({ variant = 'full', linkTo = '/', light = false }) => {
  const textColor = light ? '#FFFFFF' : '#1A237E';
  const taglineColor = light ? 'rgba(255,255,255,0.75)' : '#4A4A6A';

  const content = (
    <Box sx={{ display: 'inline-flex', flexDirection: 'column', lineHeight: 1 }}>
      <Typography
        component="span"
        sx={{
          fontFamily: '"Inter", sans-serif',
          fontWeight: 800,
          fontSize: variant === 'full' ? { xs: '1.35rem', sm: '1.5rem' } : '1.1rem',
          letterSpacing: '0.12em',
          color: textColor,
          userSelect: 'none',
        }}
      >
        SHADOW
        <Box
          component="span"
          sx={{ color: '#00897B' }}
        >
          NET
        </Box>
      </Typography>
      {variant === 'full' && (
        <Typography
          component="span"
          sx={{
            fontSize: '0.65rem',
            fontWeight: 500,
            letterSpacing: '0.08em',
            color: taglineColor,
            textTransform: 'uppercase',
            mt: '2px',
          }}
        >
          Detect problems before they become complaints
        </Typography>
      )}
    </Box>
  );

  return (
    <Link to={linkTo} style={{ textDecoration: 'none' }}>
      {content}
    </Link>
  );
};

export default Logo;
