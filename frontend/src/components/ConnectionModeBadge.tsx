import Chip from '@mui/material/Chip';

import type { ConnectionMode } from '../types/provider';

export interface ConnectionModeBadgeProps {
  mode: ConnectionMode;
}

export default function ConnectionModeBadge({ mode }: ConnectionModeBadgeProps) {
  return <Chip label={mode === 'wifi' ? 'Wi-Fi' : 'Serial'} size="small" variant="outlined" />;
}
