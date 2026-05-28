import Box from '@mui/material/Box';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';

import type { Provider } from '../types/provider';
import MascotMood from './MascotMood';
import PixelProgressBar from './PixelProgressBar';

export interface DevicePreviewProps {
  providers: Provider[];
  status: Provider['status'];
}

export default function DevicePreview({ providers, status }: DevicePreviewProps) {
  return (
    <Box
      sx={{
        borderRadius: '8px',
        border: '1px solid',
        borderColor: 'divider',
        bgcolor: '#202927',
        p: 2,
      }}
    >
      <Stack spacing={1.5}>
        <Typography fontWeight={800}>ESP32 Preview</Typography>
        <Box
          sx={{
            bgcolor: '#0a1110',
            border: '8px solid #303a38',
            borderRadius: '6px',
            aspectRatio: '4 / 3',
            p: 1.5,
            display: 'grid',
            gridTemplateColumns: '1fr auto',
            gap: 1.5,
            alignItems: 'center',
          }}
        >
          <Stack spacing={1}>
            {providers.map((provider) => (
              <Box key={provider.id}>
                <Stack direction="row" justifyContent="space-between" spacing={1}>
                  <Typography sx={{ fontFamily: 'monospace', fontSize: 12 }} fontWeight={800}>
                    {provider.displayName}
                  </Typography>
                  <Typography sx={{ fontFamily: 'monospace', fontSize: 12 }}>{provider.usagePercent}%</Typography>
                </Stack>
                <PixelProgressBar percent={provider.usagePercent} status={provider.status} height={8} />
              </Box>
            ))}
          </Stack>
          <MascotMood status={status} size="sm" />
        </Box>
      </Stack>
    </Box>
  );
}
