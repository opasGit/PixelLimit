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
import type { Provider, ProviderId, SystemStatus } from '../types/provider';
import type { PaletteKey } from '../lib/palette';
import { PROVIDER_META, remainingPercentForProvider, riskPercentForProvider } from '../lib/providers';
import ConnectionModeBadge from './ConnectionModeBadge';
import DevicePreview from './DevicePreview';
import MascotMood from './MascotMood';
import PaletteSelector from './PaletteSelector';
import ProviderStatusCard from './ProviderStatusCard';
import ProviderStatusRow from './ProviderStatusRow';
import ScreenModeSelector, { type ScreenMode } from './ScreenModeSelector';
import UsageEditForm from './UsageEditForm';

function getActiveProvider(providers: Provider[]): ProviderId {
  if (!providers.length) return 'claude';
  return providers.reduce((max, p) => (riskPercentForProvider(p) > riskPercentForProvider(max) ? p : max)).id;
}

export default function DashboardPage() {
  const [status, setStatus] = useState<SystemStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [editingProviderId, setEditingProviderId] = useState<Provider['id'] | null>(null);
  const [screenMode, setScreenMode] = useState<ScreenMode>('mascot-hero');
  const [paletteKey, setPaletteKey] = useState<PaletteKey>('color');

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

  const activeProviderId = status ? getActiveProvider(status.providers) : 'claude';
  const activeProvider = status?.providers.find((p) => p.id === activeProviderId);
  const activePct = activeProvider ? remainingPercentForProvider(activeProvider) : 100;

  return (
    <Box component="main" sx={{ minHeight: '100vh', py: { xs: 2.5, md: 5 } }}>
      <Container maxWidth="lg">
        <Stack spacing={3}>
          {/* Header */}
          <Stack direction={{ xs: 'column', sm: 'row' }} justifyContent="space-between" alignItems={{ sm: 'center' }} spacing={1}>
            <Box>
              <Typography component="h1" variant="h4" fontWeight={800}>
                PixelLimit
              </Typography>
              <Typography color="text.secondary" variant="body2">
                CLAUDE · CODEX · GEMINI usage monitor
              </Typography>
            </Box>
            {status ? <ConnectionModeBadge mode={status.connectionMode} /> : null}
          </Stack>

          {/* Toolbar */}
          <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1.5} alignItems={{ sm: 'center' }}>
            <ScreenModeSelector value={screenMode} onChange={setScreenMode} />
            <PaletteSelector value={paletteKey} onChange={setPaletteKey} />
          </Stack>

          {error ? <Alert severity="warning">{error}</Alert> : null}

          {!status && !error ? (
            <Stack alignItems="center" sx={{ py: 8 }}>
              <CircularProgress />
            </Stack>
          ) : null}

          {status ? (
            <>
              {/* Mascot Hero */}
              {screenMode === 'mascot-hero' && (
                <Stack spacing={3}>
                  <Box
                    sx={{
                      display: 'grid',
                      gridTemplateColumns: { xs: '1fr', md: 'minmax(0, 1fr) 320px' },
                      gap: 2,
                      alignItems: 'stretch',
                    }}
                  >
                    <DevicePreview providers={status.providers} />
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
                      <MascotMood pct={activePct} providerKey={activeProviderId} paletteKey={paletteKey} size="lg" />
                      <Typography variant="caption" color="text.secondary" sx={{ mt: 1 }}>
                        {PROVIDER_META[activeProviderId].name} · {activePct}%
                      </Typography>
                    </Box>
                  </Box>
                </Stack>
              )}

              {/* Dashboard List */}
              {screenMode === 'dashboard-list' && (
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
              )}

              {/* Landscape Stats */}
              {screenMode === 'landscape-stats' && (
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
              )}
            </>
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
