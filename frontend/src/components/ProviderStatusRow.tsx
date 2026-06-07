import Box from '@mui/material/Box';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import Button from '@mui/material/Button';

import type { Provider } from '../types/provider';
import { PROVIDER_META } from '../lib/providers';
import PixelProgressBar from './PixelProgressBar';

export interface ProviderStatusRowProps {
  provider: Provider;
  onEdit: (id: Provider['id']) => void;
}

export default function ProviderStatusRow({ provider, onEdit }: ProviderStatusRowProps) {
  const brandColor = PROVIDER_META[provider.id].color;
  return (
    <Stack direction="row" spacing={0} alignItems="stretch" sx={{ minHeight: 52 }}>
      <Box sx={{ width: 4, minWidth: 4, bgcolor: brandColor, borderRadius: '2px 0 0 2px', mr: 1.5 }} />
      <Box sx={{ width: 92, minWidth: 92, display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
        <Typography fontWeight={800} lineHeight={1.1}>
          {provider.displayName}
        </Typography>
        <Typography color="text.secondary" variant="caption">
          {provider.remaining} left
        </Typography>
      </Box>

      <Box sx={{ flex: 1, minWidth: 0, display: 'flex', alignItems: 'center', mx: 1.5 }}>
        <PixelProgressBar percent={provider.usagePercent} brandColor={brandColor} />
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
