import Box from '@mui/material/Box';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import Button from '@mui/material/Button';

import type { Provider } from '../types/provider';
import PixelProgressBar from './PixelProgressBar';

export interface ProviderStatusRowProps {
  provider: Provider;
  onEdit: (id: Provider['id']) => void;
}

export default function ProviderStatusRow({ provider, onEdit }: ProviderStatusRowProps) {
  return (
    <Stack direction="row" spacing={1.5} alignItems="center" sx={{ minHeight: 52 }}>
      <Box sx={{ width: 92, minWidth: 92 }}>
        <Typography fontWeight={800} lineHeight={1.1}>
          {provider.displayName}
        </Typography>
        <Typography color="text.secondary" variant="caption">
          {provider.remaining} left
        </Typography>
      </Box>

      <Box sx={{ flex: 1, minWidth: 0 }}>
        <PixelProgressBar percent={provider.usagePercent} status={provider.status} />
      </Box>

      <Typography sx={{ width: 44, textAlign: 'right' }} variant="body2" fontWeight={700}>
        {provider.usagePercent}%
      </Typography>

      <Button size="small" variant="text" onClick={() => onEdit(provider.id)}>
        Edit
      </Button>
    </Stack>
  );
}
