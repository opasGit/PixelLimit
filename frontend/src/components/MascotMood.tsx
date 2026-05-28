import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';

import type { ProviderStatus } from '../types/provider';

export interface MascotMoodProps {
  status: ProviderStatus;
  size?: 'sm' | 'md' | 'lg';
}

const MOOD_MAP: Record<ProviderStatus, { label: string; face: string; color: string }> = {
  normal: { label: 'calm', face: ':)', color: '#41d18d' },
  warning: { label: 'alert', face: ':|', color: '#e5c14f' },
  critical: { label: 'critical', face: '!!', color: '#ff5f57' },
  offline: { label: 'offline', face: '--', color: '#69716f' },
};

const SIZE_MAP = {
  sm: 44,
  md: 64,
  lg: 88,
};

export default function MascotMood({ status, size = 'md' }: MascotMoodProps) {
  const mood = MOOD_MAP[status];
  const pixelSize = SIZE_MAP[size];

  return (
    <Box
      aria-label={`Mascot mood ${status}`}
      sx={{
        display: 'grid',
        placeItems: 'center',
        gap: 0.5,
      }}
    >
      <Box
        sx={{
          width: pixelSize,
          height: pixelSize,
          display: 'grid',
          placeItems: 'center',
          bgcolor: mood.color,
          color: '#101414',
          border: '4px solid rgba(255,255,255,0.18)',
          borderRadius: '6px',
          boxShadow: `0 0 22px ${mood.color}55`,
          fontFamily: 'monospace',
          fontWeight: 900,
          fontSize: size === 'lg' ? 28 : 20,
          imageRendering: 'pixelated',
        }}
      >
        {mood.face}
      </Box>
      <Typography color="text.secondary" variant="caption">
        {mood.label}
      </Typography>
    </Box>
  );
}
