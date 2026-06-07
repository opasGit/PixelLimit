import { render, screen } from '@testing-library/react';

import PixelProgressBar from './PixelProgressBar';

test('renders a meter with the current percent', () => {
  render(<PixelProgressBar percent={82} brandColor="#D97757" />);

  const meter = screen.getByRole('meter', { name: '82% used' });

  expect(meter).toHaveAttribute('aria-valuenow', '82');
});

test('clamps progress values to the valid range', () => {
  render(<PixelProgressBar percent={120} brandColor="#10A37F" />);

  expect(screen.getByRole('meter', { name: '100% used' })).toHaveAttribute('aria-valuenow', '100');
});
