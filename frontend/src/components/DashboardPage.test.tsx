import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { vi } from 'vitest';

import { mockSystemStatus } from './testData';
import DashboardPage from './DashboardPage';

vi.mock('../services/api', () => ({
  getStatus: vi.fn(async () => mockSystemStatus),
  updateProvider: vi.fn(),
}));

test('renders the three provider dashboard and ESP32 preview', async () => {
  render(<DashboardPage />);

  expect(await screen.findAllByText('CLAUDE')).not.toHaveLength(0);
  expect(screen.getAllByText('CODEX')).not.toHaveLength(0);
  expect(screen.getAllByText('GEMINI')).not.toHaveLength(0);
  expect(screen.getByText('ESP32 Preview')).toBeInTheDocument();
});

test('shows mascot mood for the most-used provider', async () => {
  render(<DashboardPage />);

  // GEMINI has usagePercent=97 (highest) → 3% remaining → 'dead' mood
  expect(await screen.findAllByLabelText('Mascot mood dead')).not.toHaveLength(0);
});

test('switches between dashboard list and landscape stats modes', async () => {
  const user = userEvent.setup();
  render(<DashboardPage />);

  await screen.findByText('ESP32 Preview');

  await user.click(screen.getByRole('button', { name: 'Dashboard List' }));
  expect(screen.getByText('45%')).toBeInTheDocument();
  expect(screen.getAllByRole('button', { name: 'Edit' })).toHaveLength(3);

  await user.click(screen.getByRole('button', { name: 'Landscape Stats' }));
  expect(screen.getByText('45% used · 550/1000 remaining')).toBeInTheDocument();
  expect(screen.getByText('82% used · 90/500 remaining')).toBeInTheDocument();
});
