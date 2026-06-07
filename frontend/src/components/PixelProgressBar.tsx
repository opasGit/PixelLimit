import Box from '@mui/material/Box';

export interface PixelProgressBarProps {
  percent: number;
  brandColor: string;
  height?: number;
}

export default function PixelProgressBar({ percent, brandColor, height = 10 }: PixelProgressBarProps) {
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
            bgcolor: filled ? brandColor : 'rgba(255,255,255,0.1)',
            borderRadius: '1px',
            boxShadow: filled ? `0 0 8px ${brandColor}55` : 'none',
          }}
        />
      ))}
    </Box>
  );
}
