import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { vi } from 'vitest';

import { mockProviders } from './testData';
import UsageEditForm from './UsageEditForm';

test('submits edited usage payload', async () => {
  const user = userEvent.setup();
  const onSave = vi.fn();

  render(<UsageEditForm provider={mockProviders[0]} onSave={onSave} onCancel={vi.fn()} />);

  await user.clear(screen.getByLabelText('Usage'));
  await user.type(screen.getByLabelText('Usage'), '90');
  await user.clear(screen.getByLabelText('Remaining'));
  await user.type(screen.getByLabelText('Remaining'), '100');
  await user.click(screen.getByRole('button', { name: 'Save' }));

  expect(onSave).toHaveBeenCalledWith('claude', {
    usagePercent: 90,
    limit: 1000,
    remaining: 100,
    resetTime: '2026-05-29T00:00:00Z',
  });
});

test('prevents submit when usage is outside 0 to 100', async () => {
  const user = userEvent.setup();
  const onSave = vi.fn();

  render(<UsageEditForm provider={mockProviders[0]} onSave={onSave} onCancel={vi.fn()} />);

  await user.clear(screen.getByLabelText('Usage'));
  await user.type(screen.getByLabelText('Usage'), '101');
  await user.click(screen.getByRole('button', { name: 'Save' }));

  expect(screen.getByText('Usage must be between 0 and 100')).toBeInTheDocument();
  expect(onSave).not.toHaveBeenCalled();
});
