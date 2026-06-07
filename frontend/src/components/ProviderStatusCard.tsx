import Box from '@mui/material/Box';
import Chip from '@mui/material/Chip';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';

import type { Provider } from '../types/provider';
import { PROVIDER_META } from '../lib/providers';
import PixelProgressBar from './PixelProgressBar';

export interface ProviderStatusCardProps {
  provider: Provider;
}

export default function ProviderStatusCard({ provider }: ProviderStatusCardProps) {
  const brandColor = PROVIDER_META[provider.id].color;
  return (
    <Box
      sx={{
        border: '1px solid',
        borderColor: 'divider',
        borderRadius: 2,
        p: 2,
        bgcolor: 'background.paper',
      }}
    >
      <Stack spacing={1.25}>
        <Stack direction="row" alignItems="center" justifyContent="space-between" spacing={1}>
          <Typography fontWeight={800}>{provider.displayName}</Typography>
          <Chip size="small" label={provider.status} color={provider.status === 'critical' ? 'error' : 'default'} />
        </Stack>
        <PixelProgressBar percent={provider.usagePercent} brandColor={brandColor} height={12} />
        <Typography color="text.secondary" variant="body2">
          {provider.usagePercent}% used · {provider.remaining}/{provider.limit} remaining
        </Typography>
      </Stack>
    </Box>
  );
}
