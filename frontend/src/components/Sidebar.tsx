import React from 'react';
import {
  Drawer,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Toolbar,
  Box,
  Typography,
  Divider,
  Tooltip,
} from '@mui/material';
import DashboardIcon from '@mui/icons-material/Dashboard';
import LayersIcon from '@mui/icons-material/Layers';
import WarningAmberIcon from '@mui/icons-material/WarningAmber';
import BarChartIcon from '@mui/icons-material/BarChart';
import SettingsIcon from '@mui/icons-material/Settings';
import LogoutIcon from '@mui/icons-material/Logout';
import { useNavigate, useLocation } from 'react-router-dom';
import Logo from './Logo';

export const SIDEBAR_WIDTH = 240;

const menuItems = [
  { label: 'Dashboard', path: '/admin', icon: <DashboardIcon /> },
  { label: 'Candidate Groups', path: '/admin/candidate-groups', icon: <LayersIcon /> },
  { label: 'Detected Problems', path: '/admin/problems', icon: <WarningAmberIcon /> },
  { label: 'Analytics', path: '/admin/analytics', icon: <BarChartIcon /> },
  { label: 'Settings', path: '/admin/settings', icon: <SettingsIcon /> },
];

interface SidebarProps {
  mobileOpen?: boolean;
  onMobileClose?: () => void;
}

const SidebarContent: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();

  const isActive = (path: string) => {
    if (path === '/admin') return location.pathname === '/admin';
    return location.pathname.startsWith(path);
  };

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
      <Toolbar sx={{ px: 2.5, py: 2, minHeight: '72px !important' }}>
        <Logo variant="full" />
      </Toolbar>
      <Divider />

      <Box sx={{ px: 1, pt: 1.5, pb: 1 }}>
        <Typography
          variant="caption"
          sx={{
            px: 1.5,
            py: 0.5,
            display: 'block',
            fontWeight: 700,
            letterSpacing: '0.1em',
            color: 'text.secondary',
            textTransform: 'uppercase',
            fontSize: '0.65rem',
          }}
        >
          Administration
        </Typography>
      </Box>

      <List sx={{ flex: 1, px: 0 }}>
        {menuItems.map((item) => (
          <ListItem key={item.path} disablePadding>
            <Tooltip title={item.label} placement="right" arrow>
              <ListItemButton
                onClick={() => navigate(item.path)}
                selected={isActive(item.path)}
                id={`sidebar-nav-${item.label.toLowerCase().replace(/\s+/g, '-')}`}
              >
                <ListItemIcon
                  sx={{
                    color: isActive(item.path) ? 'primary.main' : 'text.secondary',
                    minWidth: 38,
                  }}
                >
                  {item.icon}
                </ListItemIcon>
                <ListItemText
                  primary={item.label}
                  slotProps={{
                    primary: {
                      sx: {
                        fontSize: '0.875rem',
                        fontWeight: isActive(item.path) ? 700 : 400,
                        color: isActive(item.path) ? 'primary.main' : 'text.primary',
                      },
                    },
                  }}
                />
              </ListItemButton>
            </Tooltip>
          </ListItem>
        ))}
      </List>

      <Divider />
      <List sx={{ px: 0, pb: 1 }}>
        <ListItem disablePadding>
          <ListItemButton
            onClick={() => navigate('/admin/login')}
            id="sidebar-logout"
          >
            <ListItemIcon sx={{ color: 'text.secondary', minWidth: 38 }}>
              <LogoutIcon />
            </ListItemIcon>
            <ListItemText
              primary="Logout"
              slotProps={{
                primary: {
                  sx: { fontSize: '0.875rem', color: 'text.secondary' },
                },
              }}
            />
          </ListItemButton>
        </ListItem>
      </List>
    </Box>
  );
};

const Sidebar: React.FC<SidebarProps> = ({ mobileOpen = false, onMobileClose }) => {
  return (
    <>
      {/* Mobile Drawer */}
      <Drawer
        variant="temporary"
        open={mobileOpen}
        onClose={onMobileClose}
        slotProps={{ root: { keepMounted: true } }}
        sx={{
          display: { xs: 'block', md: 'none' },
          '& .MuiDrawer-paper': { width: SIDEBAR_WIDTH, boxSizing: 'border-box' },
        }}
      >
        <SidebarContent />
      </Drawer>

      {/* Desktop Permanent Drawer */}
      <Drawer
        variant="permanent"
        sx={{
          display: { xs: 'none', md: 'block' },
          '& .MuiDrawer-paper': {
            width: SIDEBAR_WIDTH,
            boxSizing: 'border-box',
            position: 'relative',
            height: '100vh',
          },
        }}
        open
      >
        <SidebarContent />
      </Drawer>
    </>
  );
};

export default Sidebar;
