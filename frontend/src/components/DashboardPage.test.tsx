import { render, screen } from '@testing-library/react';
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

test('shows mascot mood from the worst provider status', async () => {
  render(<DashboardPage />);

  expect(await screen.findAllByLabelText('Mascot mood critical')).not.toHaveLength(0);
});
