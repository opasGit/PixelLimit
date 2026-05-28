import Alert from '@mui/material/Alert';
import Box from '@mui/material/Box';
import CircularProgress from '@mui/material/CircularProgress';
import Container from '@mui/material/Container';
import Dialog from '@mui/material/Dialog';
import DialogContent from '@mui/material/DialogContent';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { useEffect, useMemo, useState } from 'react';

import { getStatus, updateProvider } from '../services/api';
import type { Provider, SystemStatus } from '../types/provider';
import ConnectionModeBadge from './ConnectionModeBadge';
import DevicePreview from './DevicePreview';
import MascotMood from './MascotMood';
import ProviderStatusCard from './ProviderStatusCard';
import ProviderStatusRow from './ProviderStatusRow';
import UsageEditForm from './UsageEditForm';

const STATUS_RANK: Record<Provider['status'], number> = {
  offline: 0,
  normal: 1,
  warning: 2,
  critical: 3,
};

function getWorstStatus(providers: Provider[]): Provider['status'] {
  return providers.reduce<Provider['status']>(
    (worst, provider) => (STATUS_RANK[provider.status] > STATUS_RANK[worst] ? provider.status : worst),
    'offline',
  );
}

export default function DashboardPage() {
  const [status, setStatus] = useState<SystemStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [editingProviderId, setEditingProviderId] = useState<Provider['id'] | null>(null);

  async function loadStatus() {
    const nextStatus = await getStatus();
    setStatus(nextStatus);
    setError(null);
  }

  useEffect(() => {
    loadStatus().catch(() => setError('Backend is offline'));
  }, []);

  const editingProvider = useMemo(
    () => status?.providers.find((provider) => provider.id === editingProviderId) ?? null,
    [editingProviderId, status],
  );
  const worstStatus = status ? getWorstStatus(status.providers) : 'offline';

  return (
    <Box component="main" sx={{ minHeight: '100vh', py: { xs: 2.5, md: 5 } }}>
      <Container maxWidth="lg">
        <Stack spacing={3}>
          <Stack direction={{ xs: 'column', sm: 'row' }} justifyContent="space-between" spacing={1}>
            <Box>
              <Typography component="h1" variant="h4" fontWeight={800}>
                PixelLimit
              </Typography>
              <Typography color="text.secondary" variant="body2">
                CLAUDE, CODEX, GEMINI usage monitor
              </Typography>
            </Box>
            {status ? <ConnectionModeBadge mode={status.connectionMode} /> : null}
          </Stack>

          {error ? <Alert severity="warning">{error}</Alert> : null}

          {!status && !error ? (
            <Stack alignItems="center" sx={{ py: 8 }}>
              <CircularProgress />
            </Stack>
          ) : null}

          {status ? (
            <Stack spacing={3}>
              <Box
                sx={{
                  display: 'grid',
                  gridTemplateColumns: { xs: '1fr', md: 'minmax(0, 1fr) 320px' },
                  gap: 2,
                  alignItems: 'stretch',
                }}
              >
                <DevicePreview providers={status.providers} status={worstStatus} />
                <Box
                  sx={{
                    border: '1px solid',
                    borderColor: 'divider',
                    borderRadius: 2,
                    bgcolor: 'background.paper',
                    p: 2,
                    display: 'grid',
                    placeItems: 'center',
                  }}
                >
                  <MascotMood status={worstStatus} size="lg" />
                </Box>
              </Box>

              <Box
                sx={{
                  display: 'grid',
                  gridTemplateColumns: { xs: '1fr', md: 'repeat(3, 1fr)' },
                  gap: 2,
                }}
              >
                {status.providers.map((provider) => (
                  <ProviderStatusCard key={provider.id} provider={provider} />
                ))}
              </Box>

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
                  {status.providers.map((provider) => (
                    <ProviderStatusRow key={provider.id} provider={provider} onEdit={setEditingProviderId} />
                  ))}
                </Stack>
              </Box>
            </Stack>
          ) : null}
        </Stack>
      </Container>

      <Dialog open={Boolean(editingProvider)} onClose={() => setEditingProviderId(null)} fullWidth maxWidth="xs">
        <DialogContent>
          {editingProvider ? (
            <UsageEditForm
              provider={editingProvider}
              onCancel={() => setEditingProviderId(null)}
              onSave={async (id, payload) => {
                await updateProvider(id, payload);
                setEditingProviderId(null);
                await loadStatus();
              }}
            />
          ) : null}
        </DialogContent>
      </Dialog>
    </Box>
  );
}
