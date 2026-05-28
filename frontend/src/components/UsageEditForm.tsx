import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Stack from '@mui/material/Stack';
import TextField from '@mui/material/TextField';
import Typography from '@mui/material/Typography';
import { FormEvent, useState } from 'react';

import type { Provider, ProviderUpdateRequest } from '../types/provider';

export interface UsageEditFormProps {
  provider: Provider;
  onSave: (id: Provider['id'], data: ProviderUpdateRequest) => void | Promise<void>;
  onCancel: () => void;
}

export default function UsageEditForm({ provider, onSave, onCancel }: UsageEditFormProps) {
  const [usagePercent, setUsagePercent] = useState(String(provider.usagePercent));
  const [limit, setLimit] = useState(String(provider.limit));
  const [remaining, setRemaining] = useState(String(provider.remaining));
  const [resetTime, setResetTime] = useState(provider.resetTime ?? '');
  const [error, setError] = useState<string | null>(null);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const nextUsagePercent = Number(usagePercent);
    const nextLimit = Number(limit);
    const nextRemaining = Number(remaining);

    if (Number.isNaN(nextUsagePercent) || nextUsagePercent < 0 || nextUsagePercent > 100) {
      setError('Usage must be between 0 and 100');
      return;
    }

    if (nextRemaining > nextLimit) {
      setError('Remaining must be less than or equal to limit');
      return;
    }

    setError(null);
    void onSave(provider.id, {
      usagePercent: nextUsagePercent,
      limit: nextLimit,
      remaining: nextRemaining,
      resetTime: resetTime.trim() ? resetTime : null,
    });
  }

  return (
    <Box component="form" noValidate onSubmit={handleSubmit}>
      <Stack spacing={2}>
        <Typography fontWeight={800}>Edit {provider.displayName}</Typography>
        <TextField
          label="Usage"
          type="number"
          value={usagePercent}
          inputProps={{ min: 0, max: 100 }}
          onChange={(event) => setUsagePercent(event.target.value)}
        />
        <TextField label="Limit" type="number" value={limit} onChange={(event) => setLimit(event.target.value)} />
        <TextField
          label="Remaining"
          type="number"
          value={remaining}
          onChange={(event) => setRemaining(event.target.value)}
        />
        <TextField label="Reset time" value={resetTime} onChange={(event) => setResetTime(event.target.value)} />
        {error ? (
          <Typography color="error" variant="body2">
            {error}
          </Typography>
        ) : null}
        <Stack direction="row" spacing={1} justifyContent="flex-end">
          <Button type="button" variant="text" onClick={onCancel}>
            Cancel
          </Button>
          <Button type="submit" variant="contained">
            Save
          </Button>
        </Stack>
      </Stack>
    </Box>
  );
}
