import Box from '@mui/material/Box';

import type { ProviderStatus } from '../types/provider';

const STATUS_COLORS: Record<ProviderStatus, string> = {
  normal: '#41d18d',
  warning: '#e5c14f',
  critical: '#ff5f57',
  offline: '#69716f',
};

export interface PixelProgressBarProps {
  percent: number;
  status: ProviderStatus;
  height?: number;
}

export default function PixelProgressBar({ percent, status, height = 10 }: PixelProgressBarProps) {
  const clampedPercent = Math.max(0, Math.min(100, percent));
  const cells = Array.from({ length: 20 }, (_, index) => index < Math.round(clampedPercent / 5));

  return (
    <Box
      aria-label={`${clampedPercent}% used`}
      role="meter"
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={clampedPercent}
      sx={{
        display: 'grid',
        gridTemplateColumns: 'repeat(20, 1fr)',
        gap: '2px',
        height,
        width: '100%',
      }}
    >
      {cells.map((filled, index) => (
        <Box
          key={index}
          sx={{
            bgcolor: filled ? STATUS_COLORS[status] : 'rgba(255,255,255,0.1)',
            borderRadius: '1px',
            boxShadow: filled ? `0 0 8px ${STATUS_COLORS[status]}55` : 'none',
          }}
        />
      ))}
    </Box>
  );
}
